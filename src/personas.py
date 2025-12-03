import json
from pathlib import Path

class Persona:
    def __init__(self, author_id, name, sample_posts):
        self.id = author_id
        self.name = name
        self.sample_posts = sample_posts

class PersonaManager:
    def __init__(self, data_dir: Path):
        self.personas = []
        self.load_personas(data_dir)

    def load_personas(self, data_dir: Path):
        if not data_dir.exists():
            raise FileNotFoundError(f"Папка {data_dir} не найдена.")
        for file_path in data_dir.glob("*.json"):
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)
                persona = Persona(
                    author_id=data.get("author_id"),
                    name=data.get("name", data.get("author_id")),  # если name нет, используем id
                    sample_posts=data.get("sample_posts", [])
                )
                self.personas.append(persona)

    def get_persona_by_name(self, name: str):
        for p in self.personas:
            if p.name == name:
                return p
        return None

    def get_persona_by_id(self, author_id: str):
        for p in self.personas:
            if p.id == author_id:
                return p
        return None
