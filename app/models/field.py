from uuid import uuid4
from app.extensions import db


class Field(db.Model):
    __tablename__ = 'fields'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    register_id = db.Column(db.String(36), db.ForeignKey('registers.id'), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    bit_high = db.Column(db.Integer, nullable=False)
    bit_low = db.Column(db.Integer, nullable=False)
    width = db.Column(db.Integer, nullable=False)
    access_type = db.Column(db.String(10), nullable=False)
    reset_value = db.Column(db.BigInteger, nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_reserved = db.Column(db.Boolean, default=False)

    __table_args__ = (
        db.UniqueConstraint('register_id', 'name'),
    )

    def __repr__(self):
        return f'<Field {self.name} [{self.bit_high}:{self.bit_low}]>'

    def to_dict(self):
        return {
            'name': self.name,
            'bit_high': self.bit_high,
            'bit_low': self.bit_low,
            'width': self.width,
            'access': self.access_type,
            'reset_value': self.reset_value,
            'description': self.description,
            'is_reserved': self.is_reserved
        }
