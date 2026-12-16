from pathlib import Path


class ProjectPaths:
    def __init__(self, project: Path, data: Path, results: Path):
        self.project = project
        self.data = data
        self.results = results


def calculate_project_paths(main_path: str) -> ProjectPaths:
    main_file_path = Path(main_path).absolute()

    src_path = main_file_path.parent
    project_path = src_path.parent

    data_path = project_path / "data"
    results_path = project_path / "results"

    return ProjectPaths(project_path, data_path, results_path)


def create_directory(path: Path):
    absolute_path = path.absolute()

    if absolute_path.is_file():
        absolute_path = absolute_path.parent

    absolute_path.mkdir(parents=True, exist_ok=True)
