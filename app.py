from flask import Flask, render_template, request ,redirect , session,flash,url_for
from model import db, Role, Doctor,Patient, Appointment,Admin,Department, Treatment,Blocked,DoctorAvailability
from flask_migrate import Migrate

from datetime import datetime,timedelta 






def create_app():
    app=Flask(__name__,)
    app.config.from_pyfile('config.py')
    return app

app=create_app()
db.init_app(app) #You are telling SQLAlchemy (db) —
                   #“Hey, here’s my Flask app! Please connect yourself to it.”

migrate=Migrate(app,db) #“Hey Migrate, here’s my app and its database
                        # — now manage all table updates automatically!”





# Home page

@app.route("/")
def home_page():
    patients=Patient.query.all()

    return render_template("home.html")

# Admin login route

@app.route("/admin_login", methods=['GET','POST'])
def admin_login():
    if request.method=='GET':
        return render_template("admin/login.html")

    else:
        form_email=request.form.get('email')
        form_password=request.form.get('password')

        admin_check=Admin.query.filter_by(email=form_email).first()
        doctor_count=Doctor.query.count()
        patient_count=Patient.query.count()
        appointment_count=Appointment.query.count()

        
        if admin_check:
            if admin_check.password==form_password:
                session['email']=form_email
                session['f_rid']=admin_check.role_id
                return redirect(url_for('dashboard'))
            else:
                 
                flash("wrong password , try again")
                return redirect('/admin_login')

        else:
             
            flash("You are not the admin, Please check you email")
            return redirect('/admin_login')



# Patient login route

        


@app.route("/patient_login", methods=['GET','POST'])


def patient_login():
    if request.method=='GET':
        return render_template('patient/login.html')

    else:
        form_email=request.form.get('email')
        form_password=request.form.get('password')

        #check if patient exist
        check_patient=Patient.query.filter_by(email=form_email).first()
        if check_patient:
            if check_patient.is_active==False:
                flash('you are blocked')
                return redirect(url_for('home_page'))
            
            if check_patient.password==form_password  :
                print("Login Successful going to dashboard")
                flash("Login Successful")
                session['email']=form_email
                session['f_rid']=check_patient.role_id
                session['patient_id']=check_patient.id
                session['name']=check_patient.full_name


                name=check_patient.full_name
                return redirect(url_for('dashboard'))

            else:
                 
                flash("Incorrect Password")
                return redirect("/patient_login")

        else:
             
            flash("Patient does not register please register")
            return redirect("/patient_signup")





# Doctor login route
          
         

@app.route("/doctor_login", methods=['GET','POST'])

def doctor_login():
    if request.method=='GET':
        return render_template('doctor/login.html')
    
    else:
        form_email=request.form.get('email')
        form_password=request.form.get('password')

        check_doctor=Doctor.query.filter_by(email=form_email).first()

        
        if check_doctor:

            if check_doctor.is_active==False:
                flash('You are blocked , you can not login')
                return redirect(url_for('home_page'))
        
            if check_doctor.password==form_password:
                print("doctor exist")
                flash("login successful")
                session['email']=form_email
                session['password']=form_password
                session['name']=check_doctor.full_name
                session['f_rid']=check_doctor.role_id
                session['doctor_id']=check_doctor.id
                return redirect(url_for('dashboard'))

            else:
                flash("Incorrect password",'error')
                return redirect(url_for('doctor_login'))




        else:
            flash("Doctor does not exist",'error') 
            return redirect(url_for('doctor_login'))
                  


# Patient signup route
      


@app.route("/patient_signup", methods=['GET','POST'])

def patient_signup():

    if request.method=="GET":
        return render_template('patient/signup.html')

    else:
        form_email=request.form.get("email")
        form_password=request.form.get("password")
        form_disease=request.form.get("disease")
        form_dobString=request.form.get("dob")
        form_dob=datetime.strptime(form_dobString, "%Y-%m-%d").date()
        form_phone=request.form.get("phone")
        form_gender=request.form.get("gender")
        form_fullname=request.form.get("fullname")

        check_patient=Patient.query.filter_by(email=form_email).first()

        if check_patient:
            print("patient already register , please login")
            flash("patient already exist , please login")
            return redirect("/patient_login")
        else:
            new_patient=Patient(
                 
                email=form_email,
                password=form_password,
                role_id=3, # default role as a patient
                dob=form_dob,
                gender=form_gender,
                full_name=form_fullname,
                phone=form_phone,
                disease=form_disease
            )

            db.session.add(new_patient)
            db.session.commit()
            print("patient registered successfully, please login")
            flash("patient registered successfully, please login")
            return redirect("/patient_login")

# Dashboard routes for all (patient, doctor and admin)

@app.route("/dashboard" , methods=['GET','POST'])
def dashboard():
    jinjaemail=session.get("email")
    role=session.get("f_rid")

    if role:
        role=int(role)
    
    if role==1:
        appointments=Appointment.query.all()
        doctor_count=Doctor.query.count()
        patient_count=Patient.query.count()
        appointment_count=Appointment.query.count()
        

        return render_template("admin/dashboard.html", doctor_count=doctor_count,patient_count=patient_count,appointment_count=appointment_count,appointments=appointments)

    elif role==2 :
        doctor=Doctor.query.filter_by(id=session['doctor_id']).first()
        appointments=Appointment.query.filter_by(doctor_id=session['doctor_id']).all()
        unique_patient_name={appointment.patient.full_name for appointment in appointments}
        treatments=Treatment.query.filter_by(doctor_id=session.get('doctor_id')).all()

        return render_template("doctor/dashboard.html" , name=session['name'],doctor=doctor,appointments=appointments,unique_name=unique_patient_name,treatments=treatments)

    elif role==3 :
        departments=Department.query.all()
        doctors=Doctor.query.filter_by(is_active=True)
        appointments=Appointment.query.filter_by(patient_id=session['patient_id'])

        return render_template ("patient/dashboard.html", name=session['name'],departments=departments ,doctors=doctors,appointments=appointments )



# here we are adding doctor 

@app.route("/add_doctor",methods=['GET','POST'])
def add_doctor():
    if request.method=='GET':
        return render_template('admin/add_doctor.html')

    else:
        doctor_name=request.form.get('name')
        form_password=request.form.get('password')
        form_email=request.form.get('email')
        form_phone=int(request.form.get('phone'))
        form_specialization=request.form.get('specialization')
        department=Department.query.filter_by(name=form_specialization).first()

        

        check_doctor=Doctor.query.filter_by(email=form_email).first()

        if check_doctor:
            flash("doctor already exist")
            return redirect(url_for('dashboard'))
        
        else:
            if not department:
                new_department=Department(
                    name=form_specialization,
                    
                )
                db.session.add(new_department)
                db.session.commit()
            

            new_doctor=Doctor(
                password=form_password,
                full_name=doctor_name,
                email=form_email,
                phone=form_phone,
                department=form_specialization

            )

            db.session.add(new_doctor)
            db.session.commit()
            flash('doctor added successfully')
            return redirect(url_for('dashboard'))

   
@app.route("/add_patient", methods=['GET','POST'])
def add_patient():
    if request.method=='GET':
        return render_template('admin/add_patient.html')
    else:
        form_name=request.form.get('full_name')
        form_password=request.form.get('password')
        form_email=request.form.get('email')
        form_phone=request.form.get('phone')
        form_dob_str=request.form.get('dob')
        form_dob=datetime.strptime(form_dob_str,"%Y-%m-%d").date()
        form_disease=request.form.get('disease')
        form_gender=request.form.get('gender')


        check_patient=Patient.query.filter_by(email=form_email).first()

        if check_patient:
            flash('Patient Already Exist')
            return redirect(url_for('dashboard'))

        else:
            new_patient=Patient(
                full_name=form_name,
                password=form_password,
                email=form_email,
                phone=form_phone,
                dob=form_dob,
                disease=form_disease,
                gender=form_gender
            )

            db.session.add(new_patient)
            db.session.commit()
            flash('Patient added successfully')
            return redirect(url_for('dashboard'))

    

# here we are creating role



def create_roles():
    check_admin=Role.query.filter_by(name="Admin").first()
    if not check_admin:
        admin_role=Role(
            name="Admin",
            description="Administrator or Superuser"
        )
        db.session.add(admin_role)
        db.session.commit()

    check_doctor=Role.query.filter_by(name="Doctor").first()
    if not check_doctor:
        doctor_role=Role(
            name="Doctor",
            description="health redefined"
        )

        db.session.add(doctor_role)
        db.session.commit()

    check_patient=Role.query.filter_by(name="Patient").first()

    if not check_patient:
        patient_role=Role(
            name="Patient",
            description="i want good health"

        )

        db.session.add(patient_role)
        db.session.commit()


@app.route("/edit_doctor/<argid>", methods=['GET','POST'])
def edit_doctor(argid):
    if session['f_rid']!=1 and session['f_rid']!=2 :
        flash("You can't edit this profile")
        return redirect(url_for('doctor_profile' , argid=argid))
    else:
        if request.method=='GET':
            doctor=Doctor.query.filter_by(id=argid).first()
            if not doctor:
                flash("Dcotor does not esixt")
                return redirect(url_for('dashboard'))

            else:

                return render_template('admin/edit_doctor.html',doctor=doctor)

        else:
            form_password=request.form.get('password')
            form_department=request.form.get('department')
            form_name=request.form.get('full_name')
            form_email=request.form.get('email')
            form_phone=request.form.get('phone')
            
            check_doctor=Doctor.query.filter_by(id=argid).first()

            if not check_doctor :
                flash('Doctor does not Exist')
                return redirect(url_for('dashboard'))

            else:
                check_doctor.password=form_password
                check_doctor.department=form_department
                check_doctor.full_name=form_name
                check_doctor.email=form_email
                check_doctor.phone=form_phone
                

                db.session.commit()
                flash('Doctor details updated')
                return redirect(url_for('dashboard'))


@app.route('/edit_patient' , methods=['GET','POST'])
@app.route('/edit_patient/<argid>' , methods=['GET','POST'])
def edit_patient(argid=None):

    # case1- when patient is editing their proifle 

    if argid==None:
        if 'patient_id' not in session:
            flash('please login first')
            return redirect(url_for('patient_login'))

        else:
            check_patient=Patient.query.filter_by(id=session['patient_id']).first()
            if request.method=='GET':
                return render_template('admin/edit_patient.html',patient=check_patient)

            else:
                form_password=request.form.get('password')
                form_disease=request.form.get('disease')
                form_name=request.form.get('full_name')
                form_email=request.form.get('email')
                form_phone=request.form.get('phone')

                check_patient.password=form_password
                check_patient.disease=form_disease
                check_patient.full_name=form_name
                check_patient.email=form_email
                check_patient.phone=form_phone  
                db.session.commit()
                flash('Patient details updated')
                return redirect(url_for('dashboard')) 


    else:
        check_patient=Patient.query.filter_by(id=argid).first()
        if not check_patient:
            flash('patient does not exits') 
            return redirect(url_for('patient_profile'))

        else:
            if request.method=='GET':
                return render_template('admin/edit_patient.html',patient=check_patient)

            else:
                form_password=request.form.get('password')
                form_disease=request.form.get('disease')
                form_name=request.form.get('full_name')
                form_email=request.form.get('email')
                form_phone=request.form.get('phone')

                check_patient.password=form_password
                check_patient.disease=form_disease
                check_patient.full_name=form_name
                check_patient.email=form_email
                check_patient.phone=form_phone  
                db.session.commit()
                flash('Patient details updated')
                return redirect(url_for('dashboard')) 


@app.route('/search_docpat', methods=['POST'])
def search_docpat():
    query=request.form.get('query').strip()
    categories=request.form.get('categories')


    if categories=='doctor':
        # Search doctor by name, email, or phone
        doctor = Doctor.query.filter(
            (Doctor.full_name.ilike(f"%{query}%")) |
            (Doctor.department.ilike(f"%{query}%"))
        ).first()  


        if doctor:
            return redirect(url_for('doctor_profile', argid=doctor.id))

        else:
            flash('No matching doctor found')
            return redirect(url_for('dashboard'))

 
    if categories=='patient':
        patient = Patient.query.filter(
            (Patient.full_name.ilike(f"%{query}%")) |
            (Patient.email.ilike(f"%{query}%")) |
            (Patient.id.ilike(f"%{query}%"))
            ).first()

        if patient:
            return redirect(url_for('patient_profile', argid=patient.id))

        else:
            flash("No matching  patient found.")
            return redirect(url_for('dashboard'))


    
    # If not doctor, search patient
    

@app.route('/admin_logout', methods=['GET'])
def doctor_logout():
    session.clear()
    flash('Logout Successfully!' ,'success')
    return redirect(url_for('home_page'))



@app.route('/doctor_profile/<argid>', methods=['GET'])
def doctor_profile(argid):
    doctor=Doctor.query.filter_by(id=argid).first()
    if not doctor:
        flash('Dcotor not found')
        return redirect(url_for('dashboard'))

    
    return render_template('admin/doctor_profile.html',doctor=doctor)

    
        


@app.route('/patient_profile/<argid>',methods=['GET'])
def patient_profile(argid):
    patient=Patient.query.filter_by(id=argid).first()
    if patient:
        return render_template('admin/patient_profile.html',patient=patient)

    else:
        flash('Patient not Fount')
        return redirect(url_for('dashboard')) 


@app.route('/block_doctor/<argid>', methods=['POST'])
def block_doctor(argid):
    doctor=Doctor.query.filter_by(id=argid).first()

    if session['f_rid']!=1:
        flash('only Admin can block doctor')
        return redirect(url_for('doctor_profile',argid=argid))

    #For Block
    
    if doctor.is_active:
        doctor.is_active=False
        new_block_doctor=Blocked(
            role="Doctor",
            phone=doctor.phone,
            name=doctor.full_name
        )
        db.session.add(new_block_doctor)
       
        flash("Doctor blocked successfully!",'success')

    # for unblock 

    else:
        doctor.is_active=True
        blocked_entry=Blocked.query.filter_by(phone=doctor.phone).first()
        if blocked_entry:
            db.session.delete(blocked_entry)

        flash("Doctor unblocked successfully",'success')

    db.session.commit()
    return redirect(url_for('doctor_profile',argid=doctor.id))

@app.route('/block_patient/<argid>', methods=['POST'])
def block_patient(argid):
    patient=Patient.query.filter_by(id=argid).first()
     
    if patient.is_active:
        patient.is_active=False
        new_block_patient=Blocked(
            role='Patient',
            phone=patient.phone,
            name=patient.full_name
        )
        db.session.add(new_block_patient)
        flash("Patient blocked successfully",'success')
    else:
        patient.is_active=True
        blocked_entry=Blocked.query.filter_by(phone=patient.phone).first()
        if blocked_entry:
            db.session.delete(blocked_entry)

        flash("Patient unblocked successfully")

    db.session.commit()
    return redirect(url_for('patient_profile',argid=patient.id))



@app.route('/appointment/<int:doctor_id>/<string:date>/<string:slot>', methods=['GET','POST'])
def appointment(doctor_id,date,slot):
    appointment=Appointment.query.filter_by(appointment_date=date, appointment_time=slot).first()
    
    if session.get('f_rid')==2:
        flash("You are a doctor and you can't book appointment")
        return redirect(url_for('dashboard'))
    
    if appointment:
        flash('you have already booked a appointment at this time')
        return redirect(url_for('dashboard'))

    
    else:
        patient=Patient.query.filter_by(id=session['patient_id']).first() 
        new_appointment=Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=date,
            appointment_time=slot,
            status='booked'

        )
        db.session.add(new_appointment)
        db.session.commit()
        flash('you booked your appointment successfully')
        return redirect(url_for('dashboard'))


@app.route('/cancel_appointment/<int:doctor_id>/<string:date>/<string:time>',methods=['POST'])
def cancel_appointment(doctor_id , date , time):

    role_id=session.get('f_rid')
    if role_id==3:
        appointment=Appointment.query.filter_by(
        patient_id=session.get('patient_id'),
        doctor_id=doctor_id,
        appointment_date=date,
        appointment_time=time
    ).first()

    elif role_id==2:
        appointment=Appointment.query.filter_by(
        doctor_id=doctor_id,
        appointment_date=date,
        appointment_time=time
    ).first()

    else:
        flash('invalid role')
        return redirect(url_for('dashboard'))

    if not appointment:
        flash("Appointment not found")
        return redirect(url_for('dashboard'))

    db.session.delete(appointment)

    availability=DoctorAvailability.query.filter_by(doctor_id=doctor_id, date=date, slot=time).first()

    if role_id==2:
        if availability:
            availability.is_available=False

        else:
            availability=DoctorAvailability(
                doctor_id=doctor_id,
                date=date,
                slot=time,
                is_available=False
            )

            db.session.add(availability)


        flash('Appointment cancel successfully , slot is unavailable')

    flash('Appointment cancel successfully!')

    db.session.commit()

    return redirect(url_for('dashboard'))



    


    


     

     

    

    

     


    db.session.commit()

    flash("Your appointment is successfully deleted")
    return redirect(url_for('dashboard'))


@app.route('/check_availability/<int:doctor_id>/',methods=['GET','POST'])
def check_availability(doctor_id):
    # if "doctor_id" not in session:
    #     flash('you are not loged in')
    #     return redirect(url_for('doctor_login'))

    if session.get('f_rid')==2 or session.get('f_rid')==3:
         

        doctor=Doctor.query.filter_by(id=doctor_id).first()

        availabilities = DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
        availability_status = {}
        for a in availabilities:
            availability_status[(a.date, a.slot)] = a.is_available



        today=datetime.today().date()
        next_7days=[today + timedelta(days=i) for i in range(7)]
        booked_appointments=Appointment.query.filter_by(doctor_id=doctor_id).all()

        booked_slots={}
        for app in booked_appointments:
            day_str=app.appointment_date
            if day_str not in booked_slots:
                booked_slots[day_str]=[]
            booked_slots[day_str].append(app.appointment_time)


        return render_template('doctor/availability.html',doctor=doctor , next_7days=next_7days,booked_slots=booked_slots , availability_status=availability_status)

    else:
        flash('You can not check')
        return redirect(url_for('home_page'))
     
@app.route('/provide_availability/<int:doctor_id>/',methods=['GET','POST'])
def provide_availability(doctor_id):
    if session.get('f_rid')!=2:
        flash('you are not loged in')
        return redirect(url_for('doctor_login'))

    doctor=Doctor.query.filter_by(id=doctor_id).first()

    today=datetime.today().date()
    next_7days=[]
    for i in range(7):
        next_7days.append(today+timedelta(days=i))

    availabilities=DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
    availabilities_status={}

    for a in availabilities:
        key=(a.date,a.slot)
        value=a.is_available
        availabilities_status[key]=value





    if request.method=='GET':
        return render_template('doctor/provide_availability.html',next_7days=next_7days ,availabilities_status=availabilities_status ,doctor=doctor)


@app.route('/toggle_availability/<int:doctor_id>/<string:date>/<string:slot>' ,methods=['POST'])
def toggle_availability(doctor_id,date,slot):
    availability=DoctorAvailability.query.filter_by(
        doctor_id=doctor_id,
        date=date,
        slot=slot
    ).first()

    if not availability:
        availability=DoctorAvailability(
            doctor_id=doctor_id,
            slot=slot,
            date=date,
            is_available=True
        )

        db.session.add(availability)
    
    else:
        availability.is_available=not availability.is_available

    db.session.commit()
    flash('Availability updated')
    return redirect(url_for('provide_availability',doctor_id=doctor_id))


@app.route('/mark_as_completed/<int:appointment_id>' , methods=['POST'])
def mark_as_completed(appointment_id):
    if session.get('f_rid')!=2:
        flash('You are not a doctor')
        return redirect(url_for('dashboard'))

    appointment=Appointment.query.filter_by(id=appointment_id).first()
    if not appointment:
        flash('Appointment not fount')
        return redirect(url_for('dashboard'))

    appointment.status='completed'


    # fetch the related doctor and slot 
    doctor_id=appointment.doctor_id
    date=appointment.appointment_date
    slot=appointment.appointment_time


    availability=DoctorAvailability.query.filter_by(
        doctor_id=doctor_id,
        date=date,
        slot=slot
    ).first()

    if availability:
        availability.is_available=False

    else:
        new_availability=DoctorAvailability(
            doctor_id=doctor_id,
            slot=slot,
            date=date,
            is_available=False
        )
        db.session.add(new_availability)

    db.session.commit()
    flash('You have changed the status as completed as well the slot is become  unavailable')
    return redirect(url_for('dashboard'))



@app.route('/pd_update/<int:patient_id>/<int:doctor_id>/<int:appointment_id>', methods=['POST'])

def pd_update(patient_id,doctor_id,appointment_id):
    if session.get('f_rid')!=2:
        flash('You can not add this , you are not a doctor')
        return redirect(url_for('dashboard'))

    treatment=Treatment.query.filter_by(patient_id=patient_id,doctor_id=doctor_id,appointment_id=appointment_id).first()

    if treatment:
        treatment.prescription=request.form.get('prescription')
        treatment.diagnosis=request.form.get('diagnosis')

    else:
        new_treatment=Treatment(
            appointment_id=appointment_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            prescription=request.form.get('prescription'),
            diagnosis=request.form.get('diagnosis')

        )

        db.session.add(new_treatment)

    db.session.commit()

    flash('doctor Your patient treatment updated successfully ' )
    return redirect(url_for('dashboard'))

@app.route('/patient_history/<int:patient_id>', methods=['GET'])
def patient_history(patient_id):
    if session.get('patient_id')!=patient_id:
        flash('you are not that patient')
        return redirect(url_for('dashboard')) 

    treatments=Treatment.query.filter_by(patient_id=patient_id).all()





    return render_template('patient/history.html',treatments=treatments)


# doctor can also be able to see all their past patients history with treatment and diagnosis

@app.route('/doctor_see_patient_history/<int:doctor_id>/<int:patient_id>', methods=['GET'])
def doctor_see_patient_history(doctor_id,patient_id):
    if session.get('doctor_id')!=doctor_id:
        flash('you are not that doctor')
        return redirect(url_for('dashboard'))

    treatments=Treatment.query.filter_by(doctor_id=doctor_id,patient_id=patient_id).all()
     
     

    return render_template('doctor/patient_history.html',treatments=treatments)




# patient can also search for doctor by their name or specialization

@app.route('/search_doctor', methods=['POST'])
def search_doctor():
    if session.get('f_rid')!=3:
        flash('only patient can search for doctor')
        return redirect(url_for('dashboard'))

    query=request.form.get('query').strip()

    doctor=Doctor.query.filter(
        (Doctor.full_name.ilike(f"%{query}%"))|
        (Doctor.department.ilike(f"%{query}%"))
    ).first()


    if doctor:
        return redirect(url_for('doctor_profile',argid=doctor.id))

    else:
        flash('No matching doctor fount')
        return redirect(url_for('dashboard'))








    





    
    

    

    


    

        



    








# Auto creation for admin

def auto_admin_creation():

    check_admin_user=Admin.query.filter_by(email="Admin@gmail.com",role_id=1).first()
    if not check_admin_user:
        admin_user=Admin(
            user_name="superuser",
            email="Admin@gmail.com",
            password="Admin@123",
            id=1
        )
        db.session.add(admin_user)
        db.session.commit()
     
if __name__ =='__main__':
    with app.app_context():
        db.create_all()
        create_roles()
        auto_admin_creation()

    app.run(debug=True,port=5002)  



        


    










