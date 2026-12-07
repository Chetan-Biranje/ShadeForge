use std::{
    fs::File,
    io::Read,
    path::{Component, Path, PathBuf},
};

const MAX_BYTES: u64 = 1024 * 1024;
const MAX_ENTRIES: usize = 2_000;

pub struct Entry {
    pub name: String,
    pub directory: bool,
}

fn visible_name(name: &str) -> bool {
    let lower = name.to_ascii_lowercase();
    !name.starts_with('.')
        && !name.contains(['\\', ':'])
        && !name.chars().any(char::is_control)
        && !matches!(
            lower.as_str(),
            "node_modules" | "target" | "__pycache__" | "dist"
        )
        && !lower.contains("credential")
        && !lower.contains("secret")
        && !lower.contains("private_key")
        && !lower.starts_with("id_rsa")
        && !lower.starts_with("id_ed25519")
        && ![".pem", ".key", ".p12", ".pfx"]
            .iter()
            .any(|suffix| lower.ends_with(suffix))
}

fn resolve(root: &Path, path: &str) -> Result<PathBuf, String> {
    let mut candidate = root.to_path_buf();
    for component in Path::new(path).components() {
        let Component::Normal(name) = component else {
            return Err("Select a path inside the project.".into());
        };
        if !name.to_str().is_some_and(visible_name) {
            return Err("This path is hidden or excluded.".into());
        }
        candidate.push(name);
        let metadata = candidate
            .symlink_metadata()
            .map_err(|_| "Path is unavailable.")?;
        if metadata.file_type().is_symlink() {
            return Err("Symbolic links are excluded.".into());
        }
    }
    let final_path = candidate
        .canonicalize()
        .map_err(|_| "Path is unavailable.")?;
    if !final_path.starts_with(root) {
        return Err("Select a path inside the project.".into());
    }
    Ok(final_path)
}

pub fn list(root: &Path, path: &str) -> Result<Vec<Entry>, String> {
    let directory = resolve(root, path)?;
    let entries = directory
        .read_dir()
        .map_err(|_| "Cannot open this directory.")?;
    let mut result = Vec::new();
    for entry in entries {
        let entry = entry.map_err(|_| "Cannot read a directory entry.")?;
        let Ok(name) = entry.file_name().into_string() else {
            continue;
        };
        let kind = entry
            .file_type()
            .map_err(|_| "Cannot read a directory entry.")?;
        if visible_name(&name) && (kind.is_file() || kind.is_dir()) {
            if result.len() == MAX_ENTRIES {
                return Err("This directory exceeds the 2,000 entry limit.".into());
            }
            result.push(Entry {
                name,
                directory: kind.is_dir(),
            });
        }
    }
    result.sort_by(|left, right| {
        right
            .directory
            .cmp(&left.directory)
            .then_with(|| left.name.cmp(&right.name))
    });
    Ok(result)
}

pub fn read(root: &Path, path: &str) -> Result<String, String> {
    let path = resolve(root, path)?;
    if !path.is_file() {
        return Err("Select a regular text file.".into());
    }
    let file = File::open(path).map_err(|_| "Cannot open this file.")?;
    if !file
        .metadata()
        .map_err(|_| "Cannot read this file.")?
        .is_file()
    {
        return Err("Select a regular text file.".into());
    }
    let mut bytes = Vec::new();
    file.take(MAX_BYTES + 1)
        .read_to_end(&mut bytes)
        .map_err(|_| "Cannot read this file.")?;
    if bytes.len() as u64 > MAX_BYTES {
        return Err("This file exceeds the 1 MiB preview limit.".into());
    }
    if bytes.contains(&0) {
        return Err("This file is not UTF-8 text.".into());
    }
    String::from_utf8(bytes).map_err(|_| "This file is not UTF-8 text.".into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn project_listing_and_reads_are_bounded() {
        let tmp = std::env::temp_dir().join(format!(
            "shadeforge-{}-{}",
            std::process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(tmp.join("nested")).unwrap();
        let root = tmp.canonicalize().unwrap();
        fs::write(root.join("nested/main.py"), "print(42)").unwrap();
        fs::write(root.join(".env"), "fixture").unwrap();
        fs::write(root.join("binary"), [0]).unwrap();
        fs::write(root.join("large"), vec![b'x'; MAX_BYTES as usize + 1]).unwrap();
        #[cfg(unix)]
        std::os::unix::fs::symlink(root.join("nested"), root.join("alias")).unwrap();
        assert!(list(&root, "")
            .unwrap()
            .iter()
            .all(|entry| entry.name != ".env" && entry.name != "alias"));
        assert_eq!(read(&root, "nested/main.py").unwrap(), "print(42)");
        for blocked in ["../fixture", ".env", "binary", "large", "alias/main.py"] {
            assert!(read(&root, blocked).is_err(), "{blocked}");
        }
        fs::remove_dir_all(root).unwrap();
    }
}
