from flask_sqlalchemy import SQLAlchemy 
from datetime import datetime
from flask_migrate import Migrate
 




db=SQLAlchemy()


# table-1

class Role(db.Model):
    __tablename__='roles'
    id=db.Column(db.Integer , primary_key=True)
    name=db.Column(db.String, nullable=False)
    description=db.Column(db.String(200))

# table-2
class Admin(db.Model):

    __tablename__= 'admin'


    id=db.Column(db.Integer, primary_key=True)
    user_name=db.Column(db.String(100), unique=True, nullable=False)
    password=db.Column(db.String(100), nullable=False)
    email=db.Column(db.String(50),unique=True , nullable=False)
    role_id=db.Column(db.Integer,db.ForeignKey('roles.id'),default=1)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)


# table-3

class Department(db.Model):
    __tablename__='departments'
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String,nullable=False)
    description=db.Column(db.String)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)

# table-4

class Doctor(db.Model):
    __tablename__='doctors'
    id=db.Column(db.Integer, primary_key=True)
    password=db.Column(db.String,nullable=False)
    role_id=db.Column(db.Integer,db.ForeignKey('roles.id'),default=2)
    department_id=db.Column(db.Integer,db.ForeignKey('departments.id'))
    full_name=db.Column(db.String,nullable=False)
    email=db.Column(db.String,unique=True,nullable=False)
    phone=db.Column(db.Integer,unique=True,nullable=False)
    department=db.Column(db.String,nullable=False)
    is_active=db.Column(db.Boolean,default=True)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)

# table-5


class Patient(db.Model):
    __tablename__='patients'

    id=db.Column(db.Integer,primary_key=True)
    password=db.Column(db.String,nullable=False)
    role_id=db.Column(db.Integer,db.ForeignKey('roles.id') , default=3)
    full_name=db.Column(db.String,nullable=False)
    email=db.Column(db.String,nullable=False,unique=True)
    phone=db.Column(db.String,nullable=False, unique=True)
    dob=db.Column(db.Date,nullable=False )
    disease=db.Column(db.String,nullable=False)
    gender=db.Column(db.String,nullable=False)
    is_active=db.Column(db.Boolean,nullable=False, default=True)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)



# table-6

class Appointment(db.Model):
    __tablename__='appointments'

    id=db.Column(db.Integer,primary_key=True)
    patient_id=db.Column(db.Integer,db.ForeignKey('patients.id'),nullable=False)
    doctor_id=db.Column(db.Integer,db.ForeignKey('doctors.id'),nullable=False)
    appointment_date=db.Column(db.String,nullable=False)
    appointment_time=db.Column(db.String,nullable=False)
    status=db.Column(db.String , nullable=False)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)

    # relationship
    doctor=db.relationship('Doctor', backref='appointments',lazy=True)
    patient=db.relationship('Patient',backref='appointments',lazy=True)

#table-7

class Treatment(db.Model):
    __tablename__='treatments'

    id=db.Column(db.Integer,primary_key=True)
    appointment_id=db.Column(db.Integer,db.ForeignKey('appointments.id'))
    doctor_id=db.Column(db.Integer,db.ForeignKey('doctors.id'),nullable=False)
    patient_id=db.Column(db.Integer,db.ForeignKey('patients.id'),nullable=False)
    diagnosis=db.Column(db.String,nullable=False)
    prescription=db.Column(db.String)
    notes=db.Column(db.Text)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)

    #relationships

    doctor=db.relationship('Doctor' , backref='treatments',lazy=True)
    patient=db.relationship('Patient',backref='treatments',lazy=True)



class Blocked(db.Model):
    __tablename__='blocked'
    id=db.Column(db.Integer, primary_key=True)
    role=db.Column(db.String, nullable=False)
    phone=db.Column(db.String, nullable=False)
    name=db.Column(db.String, nullable=False)
    bloked_at=db.Column(db.DateTime, default=datetime.utcnow)
    

class DoctorAvailability(db.Model):
    __tablename__='docavailability'
    id=db.Column(db.Integer,primary_key=True)
    doctor_id=db.Column(db.Integer,db.ForeignKey('doctors.id'),nullable=False)
    slot=db.Column(db.String,nullable=False)
    date=db.Column(db.String,nullable=False)
    is_available=db.Column(db.Boolean,default=False)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)








    











