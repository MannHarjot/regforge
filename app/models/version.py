from datetime import datetime
from uuid import uuid4
from app.extensions import db


class Version(db.Model):
    __tablename__ = 'versions'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    project_id = db.Column(db.String(36), db.ForeignKey('projects.id'), nullable=False)
    version_number = db.Column(db.Integer, nullable=False)
    rdl_filename = db.Column(db.String(255), nullable=False)
    rdl_content = db.Column(db.Text, nullable=False)
    rdl_file_hash = db.Column(db.String(64), nullable=False)
    validation_status = db.Column(db.String(20), nullable=False)  # passed / passed_with_warnings / failed
    validation_report = db.Column(db.JSON, nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    registers = db.relationship(
        'Register',
        backref='version',
        lazy='dynamic',
        cascade='all, delete-orphan',
    )

    __table_args__ = (
        db.UniqueConstraint('project_id', 'version_number'),
    )

    def __repr__(self):
        return f'<Version {self.version_number} of {self.project_id}>'

    @property
    def register_count(self):
        return self.registers.count()
