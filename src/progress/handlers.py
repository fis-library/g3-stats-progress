from src.progress.services import ProgressService

service = ProgressService()

HANDLERS = {
    "libro.new": service.example
}