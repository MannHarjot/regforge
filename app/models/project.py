from datetime import datetime
from uuid import uuid4
from app.extensions import db


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    name = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    versions = db.relationship(
        'Version',
        backref='project',
        lazy='dynamic',
        cascade='all, delete-orphan',
    )

    def __repr__(self):
        return f'<Project {self.name}>'

    @property
    def latest_version(self):
        from app.models.version import Version
        return self.versions.order_by(Version.version_number.desc()).first()

    @property
    def version_count(self):
        return self.versions.count()
