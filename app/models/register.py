from uuid import uuid4
from app.extensions import db


class Register(db.Model):
    __tablename__ = 'registers'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    version_id = db.Column(db.String(36), db.ForeignKey('versions.id'), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    offset = db.Column(db.Integer, nullable=False)
    width = db.Column(db.Integer, nullable=False, default=32)
    access_type = db.Column(db.String(10), nullable=False)  # r / w / rw
    description = db.Column(db.Text, nullable=True)

    fields = db.relationship(
        'Field',
        backref='register',
        lazy='dynamic',
        cascade='all, delete-orphan',
    )

    __table_args__ = (
        db.UniqueConstraint('version_id', 'name'),
        db.UniqueConstraint('version_id', 'offset'),
    )

    def __repr__(self):
        return f'<Register {self.name} @ 0x{self.offset:04X}>'

    def fields_ordered(self):
        """Return fields sorted by bit_high descending."""
        from app.models.field import Field
        return self.fields.order_by(Field.bit_high.desc()).all()

    def to_dict(self):
        return {
            'name': self.name,
            'offset': self.offset,
            'width': self.width,
            'access': self.access_type,
            'description': self.description,
            'fields': [f.to_dict() for f in self.fields_ordered()]
        }
