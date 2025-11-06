from flask import Flask, render_template, request ,redirect , session,flash,url_for
from model import db, Role, Doctor,Patient, Appointment,Admin,Department, Treatment,Blocked
from flask_migrate import Migrate

from datetime import datetime






def create_app():
    app=Flask(__name__,)
    app.config.from_pyfile('config.py')
    return app

app=create_app()
db.init_app(app) #You are telling SQLAlchemy (db) —
                   #“Hey, here’s my Flask app! Please connect yourself to it.”

migrate=Migrate(app,db) #“Hey Migrate, here’s my app and its database
                        # — now manage all table updates automatically!”

patient_list = {"prince@gmail.com":1234 , 'anijesh@gmail.com':2345}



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
            if check_patient.password==form_password:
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
            if check_doctor.password==form_password:
                print("doctor exist")
                flash("login successful")
                session['email']=form_email
                session['password']=form_password
                session['name']=check_doctor.full_name
                session['f_rid']=check_doctor.role_id
                return redirect(url_for('dashboard'))

            else:
                flash("Incorrect password")
                return redirect(url_for('doctor_login'))


        else:
            flash("Doctor does not exist") 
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
    
    if role==1:
        doctor_count=Doctor.query.count()
        patient_count=Patient.query.count()
        appointment_count=Appointment.query.count()
        

        return render_template("admin/dashboard.html", doctor_count=doctor_count,patient_count=patient_count,appointment_count=appointment_count)

    elif role==2 :
        return render_template("doctor/dashboard.html" , name=session['name'])

    elif role==3 :
        departments=Department.query.all()
        return render_template ("patient/dashboard.html", name=session['name'],departments=departments)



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
            (Doctor.email.ilike(f"%{query}%")) |
            (Doctor.phone.ilike(f"%{query}%"))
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
            (Patient.phone.ilike(f"%{query}%"))
            ).first()

        if patient:
            return redirect(url_for('patient_profile', argid=patient.id))

        else:
            flash("No matching  patient found.")
            return redirect(url_for('dashboard'))


    
    # If not doctor, search patient
    

@app.route('/doctor_logout', methods=['GET'])
def doctor_logout():
    session.clear()
    flash('Logout Successfully' ,'success')
    return redirect(url_for('admin_login'))



@app.route('/doctor_profile/<argid>', methods=['GET'])
def doctor_profile(argid):
    doctor=Doctor.query.filter_by(id=argid).first()
    if doctor:
        return render_template('admin/doctor_profile.html',doctor=doctor)

    else:
        flash('Dcotor not found')
        return redirect(url_for('dashboard'))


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
    
    if doctor.is_active:
        doctor.is_active=False
        new_block_doctor=Blocked(
            role="Doctor",
            phone=doctor.phone,
            name=doctor.full_name
        )
        db.session.add(new_block_doctor)
        db.session.commit()
        flash("Doctor blocked successfully",'success')
    else:
        flash('Doctor is already blocked')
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
        db.session.commit()
        flash("Patient blocked successfully",'success')
    else:
        flash('Patient is already blocked')
    return redirect(url_for('patient_profile',argid=patient.id))



     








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



        


    










