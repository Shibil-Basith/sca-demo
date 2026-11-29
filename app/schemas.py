from marshmallow import Schema, ValidationError, fields, validate, validates_schema


class TaskSchema(Schema):
    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=validate.Length(min=1, max=120))
    description = fields.String(load_default="", validate=validate.Length(max=500))
    completed = fields.Boolean(load_default=False)
    created_at = fields.DateTime(dump_only=True)


class TaskUpdateSchema(Schema):
    title = fields.String(validate=validate.Length(min=1, max=120))
    description = fields.String(validate=validate.Length(max=500))
    completed = fields.Boolean()

    @validates_schema
    def require_at_least_one_field(self, data, **kwargs):
        if not data:
            raise ValidationError("Provide at least one field to update.")
