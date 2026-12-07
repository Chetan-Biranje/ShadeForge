#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod workspace;

use serde::Serialize;
use std::{path::PathBuf, sync::Mutex};
use tauri::{AppHandle, Manager, State};
use tauri_plugin_dialog::DialogExt;

#[derive(Default)]
struct Project(Mutex<Option<PathBuf>>);

impl Project {
    fn root(&self) -> Result<PathBuf, String> {
        self.0
            .lock()
            .map_err(|_| "Project is unavailable.")?
            .clone()
            .ok_or_else(|| "Open a project first.".into())
    }
}

#[derive(Serialize)]
struct ProjectInfo {
    name: String,
}

#[derive(Serialize)]
struct DirectoryEntry {
    name: String,
    directory: bool,
}

#[tauri::command]
async fn open_project(app: AppHandle) -> Result<Option<ProjectInfo>, String> {
    let selected = app
        .dialog()
        .file()
        .set_title("Open ShadeForge Project")
        .blocking_pick_folder();
    let Some(selected) = selected else {
        return Ok(None);
    };
    let root = selected
        .into_path()
        .map_err(|_| "Choose a local directory.")?
        .canonicalize()
        .map_err(|_| "Cannot access this project.")?;
    if !root.is_dir() {
        return Err("Choose a local directory.".into());
    }
    let name = root.file_name().map_or_else(
        || "Project".into(),
        |name| name.to_string_lossy().into_owned(),
    );
    let state = app.state::<Project>();
    *state.0.lock().map_err(|_| "Project is unavailable.")? = Some(root);
    Ok(Some(ProjectInfo { name }))
}

#[tauri::command]
async fn list_directory(
    state: State<'_, Project>,
    path: String,
) -> Result<Vec<DirectoryEntry>, String> {
    workspace::list(&state.root()?, &path).map(|entries| {
        entries
            .into_iter()
            .map(|entry| DirectoryEntry {
                name: entry.name,
                directory: entry.directory,
            })
            .collect()
    })
}

#[tauri::command]
async fn read_file(state: State<'_, Project>, path: String) -> Result<String, String> {
    workspace::read(&state.root()?, &path)
}

fn main() {
    tauri::Builder::default()
        .manage(Project::default())
        .plugin(tauri_plugin_dialog::init())
        .invoke_handler(tauri::generate_handler![
            open_project,
            list_directory,
            read_file
        ])
        .run(tauri::generate_context!())
        .expect("Unable to start ShadeForge");
}
