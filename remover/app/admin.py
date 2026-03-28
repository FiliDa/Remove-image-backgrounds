from sqladmin import Admin, ModelView
from fastapi import FastAPI
from .db import engine
from .models_sa import Credential, Job

class CredentialAdmin(ModelView, model=Credential):
    name_plural = "Credentials"

class JobAdmin(ModelView, model=Job):
    name_plural = "Jobs"

def setup_admin(app: FastAPI):
    admin = Admin(app, engine, base_url="/sqladmin")
    admin.add_view(CredentialAdmin)
    admin.add_view(JobAdmin)
    return admin
