import {useEffect,useState} from "react"
import {Header} from "../header.jsx"
import {apiFetch} from "../utils/api.js"
import {Link} from "react-router"
import "./staff-pages.css"

function AdminOnboardDoctor(){
    const [status,setStatus]=useState("idle")
    const [error,setError]=useState("")
    const [createdUsername,setCreatedUsername]=useState("")

    async function handleSubmit(event){
        event.preventDefault()
        const form=event.currentTarget
        const values=Object.fromEntries(new FormData(form).entries())
        const areas=[...new Set(values.areas.split(/[,\n]/).map((area)=>area.trim()).filter(Boolean))]
        if(areas.length>20){
            setError("Enter no more than 20 areas.")
            setStatus("error")
            return
        }

        setStatus("loading")
        setError("")
        setCreatedUsername("")
        try{
            const result=await apiFetch("/doctors/onboard",{
                method:"POST",
                body:JSON.stringify({
                    name:values.name.trim(),
                    specialty:values.specialty.trim(),
                    location:values.location.trim(),
                    areas,
                    username:values.username.trim(),
                    email:values.email.trim(),
                    password:values.password,
                }),
            })
            setCreatedUsername(result.username)
            setStatus("success")
            form.reset()
        }catch(requestError){
            setError(requestError.message)
            setStatus("error")
        }
    }

    return (
        <div className="staffPage">
            <Header/>
            <main className="staffMain">
                <section className="staffIntro">
                    <p className="staffEyebrow">ADMIN PORTAL</p>
                    <h1>Onboard a doctor</h1>
                    <p>Create a doctor account and profile. The doctor can then sign in through the doctor portal.</p>
                </section>
                <section className="staffCard">
                    <form className="staffForm" onSubmit={handleSubmit}>
                        <div className="staffFormGrid">
                            <label>
                                <span>Doctor's full name</span>
                                <input name="name" required minLength="2" maxLength="60" autoComplete="name"/>
                            </label>
                            <label>
                                <span>Specialty</span>
                                <input name="specialty" required minLength="2" maxLength="60" placeholder="e.g. Cardiology"/>
                            </label>
                            <label>
                                <span>Primary location</span>
                                <input name="location" required minLength="2" maxLength="60" placeholder="e.g. Main clinic"/>
                            </label>
                            <label>
                                <span>Doctor username</span>
                                <input name="username" required minLength="3" maxLength="60" autoComplete="off"/>
                            </label>
                            <label>
                                <span>Doctor email</span>
                                <input name="email" type="email" required maxLength="254" autoComplete="email"/>
                            </label>
                            <label className="staffFullWidth">
                                <span>Temporary password</span>
                                <input name="password" type="password" required minLength="12" maxLength="128" autoComplete="new-password"/>
                                <small>Use at least 12 characters. Share credentials with the doctor securely.</small>
                            </label>
                            <label className="staffFullWidth">
                                <span>Areas (optional)</span>
                                <textarea name="areas" rows="3" placeholder="One area per line or comma-separated"/>
                                <small>Up to 20 areas.</small>
                            </label>
                        </div>
                        {status==="error"?<p className="staffError" role="alert">{error}</p>:null}
                        {status==="success"?<p className="staffSuccess" role="status">Doctor account created for {createdUsername}.</p>:null}
                        <button className="staffSubmit" type="submit" disabled={status==="loading"}>
                            {status==="loading"?"Creating account...":"Create doctor account"}
                        </button>
                    </form>
                </section>
            </main>
        </div>
    )
}

function AdminDoctors(){
    const [doctors,setDoctors]=useState([])
    const [listStatus,setListStatus]=useState("loading")
    const [listError,setListError]=useState("")
    const [reloadCount,setReloadCount]=useState(0)
    const [pendingRemoval,setPendingRemoval]=useState(null)
    const [assignments,setAssignments]=useState({})
    const [actionStatus,setActionStatus]=useState("idle")
    const [actionError,setActionError]=useState("")
    const [notice,setNotice]=useState("")

    useEffect(()=>{
        let active=true
        apiFetch("/doctors/getAlldoctorsAdmin")
            .then((data)=>{
                if(active){
                    setDoctors(data)
                    setListStatus("ready")
                }
            })
            .catch((requestError)=>{
                if(active){
                    setListError(requestError.message)
                    setListStatus("error")
                }
            })
        return ()=>{active=false}
    },[reloadCount])

    async function beginRemoval(doctor){
        setActionStatus("loading-preview")
        setActionError("")
        setNotice("")
        setPendingRemoval(null)
        setAssignments({})
        try{
            const preview=await apiFetch(`/doctors/removal-preview/${doctor.id}`)
            setPendingRemoval(preview)
            setActionStatus("ready")
        }catch(requestError){
            setActionError(requestError.message)
            setActionStatus("error")
        }
    }

    async function activateDoctor(doctor){
        setActionStatus("activating")
        setActionError("")
        setNotice("")
        try{
            await apiFetch(`/doctors/activate/${doctor.id}`,{method:"POST"})
            setNotice(`${doctor.name} is active again and available for new bookings.`)
            setActionStatus("idle")
            setListStatus("loading")
            setReloadCount((count)=>count+1)
        }catch(requestError){
            setActionError(requestError.message)
            setActionStatus("error")
        }
    }

    function updateAssignment(appointmentId,doctorId){
        setAssignments((current)=>({...current,[appointmentId]:doctorId}))
    }

    async function confirmRemoval(){
        if(!pendingRemoval){
            return
        }
        const appointments=pendingRemoval.appointments
        const reassignments=appointments.map((appointment)=>({
            appointment_id:appointment.appointment_id,
            new_doctor_id:Number(assignments[appointment.appointment_id]),
        }))
        const allAppointmentsAssigned=appointments.every((appointment)=>{
            const selectedDoctorId=Number(assignments[appointment.appointment_id])
            return appointment.available_doctors.some((doctor)=>doctor.doctor_id===selectedDoctorId)
        })
        if(!allAppointmentsAssigned){
            setActionError("Assign every future appointment to an available doctor before deactivation.")
            setActionStatus("error")
            return
        }

        setActionStatus("saving")
        setActionError("")
        try{
            const result=await apiFetch(`/doctors/remove/${pendingRemoval.doctor.doctor_id}`,{
                method:"POST",
                body:JSON.stringify({reassignments}),
            })
            setNotice(`${pendingRemoval.doctor.name} is now inactive. ${result.appointments_reassigned} future appointment(s) reassigned.`)
            setPendingRemoval(null)
            setAssignments({})
            setActionStatus("idle")
            setListStatus("loading")
            setReloadCount((count)=>count+1)
        }catch(requestError){
            setActionError(requestError.message)
            setActionStatus("error")
        }
    }

    const hasUnassignableAppointment=pendingRemoval?.appointments.some((appointment)=>appointment.available_doctors.length===0)??false
    const allAppointmentsAssigned=pendingRemoval?.appointments.every((appointment)=>{
        const selectedDoctorId=Number(assignments[appointment.appointment_id])
        return appointment.available_doctors.some((doctor)=>doctor.doctor_id===selectedDoctorId)
    })??false
    const actionInProgress=["loading-preview","saving","activating"].includes(actionStatus)

    return (
        <div className="staffPage">
            <Header/>
            <main className="staffMain">
                <section className="staffIntro">
                    <p className="staffEyebrow">ADMIN PORTAL</p>
                    <h1>Doctor profiles</h1>
                    <p>View all doctor profiles and deactivate doctors without deleting their records.</p>
                    <Link className="staffSecondaryLink" to="/admin/doctors/onboard">Onboard a doctor</Link>
                </section>
                {notice?<p className="staffSuccess" role="status">{notice}</p>:null}
                {actionError&&!pendingRemoval?<p className="staffError" role="alert">{actionError}</p>:null}
                <section className="staffDoctorList" aria-live="polite">
                    {listStatus==="loading"?<p className="staffNotice">Loading doctor profiles...</p>:null}
                    {listStatus==="error"?<p className="staffError" role="alert">Unable to load doctor profiles: {listError}</p>:null}
                    {listStatus==="ready"&&doctors.length===0?<p className="staffNotice">No doctor profiles found.</p>:null}
                    {listStatus==="ready"&&doctors.map((doctor)=>(
                        <article className={`staffDoctorRow${doctor.is_active?"":" staffDoctorInactive"}`} key={doctor.id}>
                            <div className="staffDoctorInfo">
                                <div className="staffDoctorTitle">
                                    <h2>{doctor.name}</h2>
                                    <span className={`staffDoctorStatus${doctor.is_active?"":" staffDoctorStatusInactive"}`}>
                                        {doctor.is_active?"Active":"Inactive"}
                                    </span>
                                </div>
                                <p>{doctor.specialty} <span aria-hidden="true">·</span> {doctor.location}</p>
                                {doctor.email?<small className="staffDoctorEmail">{doctor.email}</small>:null}
                                <small>Profile ID: {doctor.id}</small>
                            </div>
                            {doctor.is_active
                                ?<button
                                    className="staffDeactivateButton"
                                    type="button"
                                    onClick={()=>beginRemoval(doctor)}
                                    disabled={actionInProgress||Boolean(pendingRemoval)}
                                >
                                    {actionStatus==="loading-preview"?"Loading...":"Deactivate"}
                                </button>
                                :<button
                                    className="staffActivateButton"
                                    type="button"
                                    onClick={()=>activateDoctor(doctor)}
                                    disabled={actionInProgress||Boolean(pendingRemoval)}
                                >
                                    {actionStatus==="activating"?"Activating...":"Activate"}
                                </button>}
                        </article>
                    ))}
                </section>

                {pendingRemoval?<section className="staffCard staffRemovalPanel" aria-labelledby="deactivate-heading">
                    <p className="staffEyebrow">SOFT DEACTIVATION</p>
                    <h2 id="deactivate-heading">Deactivate {pendingRemoval.doctor.name}?</h2>
                    <p className="staffRemovalDescription">The doctor profile and history will remain. Future appointments must be reassigned to an available doctor of the same specialty.</p>
                    {pendingRemoval.appointments.length===0
                        ?<p className="staffNotice">No future appointments need reassignment.</p>
                        :<div className="staffReassignmentList">
                            {pendingRemoval.appointments.map((appointment)=>(
                                <label className="staffReassignment" key={appointment.appointment_id}>
                                    <span>
                                        <strong>{appointment.patient_name}</strong>
                                        <small>{new Intl.DateTimeFormat(undefined,{dateStyle:"medium",timeStyle:"short"}).format(new Date(appointment.starts_at))}</small>
                                    </span>
                                    {appointment.available_doctors.length>0
                                        ?<select
                                            value={assignments[appointment.appointment_id]||""}
                                            onChange={(event)=>updateAssignment(appointment.appointment_id,event.target.value)}
                                        >
                                            <option value="">Choose a doctor</option>
                                            {appointment.available_doctors.map((doctor)=>(
                                                <option key={doctor.doctor_id} value={doctor.doctor_id}>{doctor.name}</option>
                                            ))}
                                        </select>
                                        :<small className="staffError">No available doctor can take this appointment. Deactivation is blocked until it is resolved.</small>}
                                </label>
                            ))}
                        </div>}
                    {actionError?<p className="staffError" role="alert">{actionError}</p>:null}
                    <div className="staffRemovalActions">
                        <button className="staffCancelButton" type="button" onClick={()=>{setPendingRemoval(null);setActionError("");setActionStatus("idle")}} disabled={actionStatus==="saving"}>Cancel</button>
                        <button
                            className="staffDeactivateButton"
                            type="button"
                            onClick={confirmRemoval}
                            disabled={actionStatus==="saving"||hasUnassignableAppointment||(pendingRemoval.appointments.length>0&&!allAppointmentsAssigned)}
                        >
                            {actionStatus==="saving"?"Deactivating...":"Mark inactive"}
                        </button>
                    </div>
                </section>:null}
            </main>
        </div>
    )
}

function DoctorSchedule(){
    const [appointments,setAppointments]=useState([])
    const [status,setStatus]=useState("loading")
    const [error,setError]=useState("")

    useEffect(()=>{
        let active=true
        apiFetch("/appointments/doctor/today")
            .then((data)=>{
                if(active){
                    setAppointments(data)
                    setStatus("ready")
                }
            })
            .catch((requestError)=>{
                if(active){
                    setError(requestError.message)
                    setStatus("error")
                }
            })
        return ()=>{active=false}
    },[])

    return (
        <div className="staffPage">
            <Header/>
            <main className="staffMain">
                <section className="staffIntro">
                    <p className="staffEyebrow">DOCTOR PORTAL</p>
                    <h1>Today's schedule</h1>
                    <p>Review your booked appointments and the reasons patients provided.</p>
                </section>
                <section className="staffAppointments" aria-live="polite">
                    {status==="loading"?<p className="staffNotice">Loading today's appointments...</p>:null}
                    {status==="error"?<p className="staffError" role="alert">Unable to load appointments: {error}</p>:null}
                    {status==="ready"&&appointments.length===0?<p className="staffNotice">You have no appointments scheduled for today.</p>:null}
                    {status==="ready"&&appointments.map((appointment)=>(
                        <article className="staffAppointment" key={appointment.appointment_id}>
                            <time>{new Intl.DateTimeFormat(undefined,{hour:"numeric",minute:"2-digit"}).format(new Date(appointment.starts_at))}</time>
                            <div>
                                <h2>{appointment.patient_name}</h2>
                                <p>{appointment.reason}</p>
                            </div>
                        </article>
                    ))}
                </section>
            </main>
        </div>
    )
}

export {AdminDoctors,AdminOnboardDoctor,DoctorSchedule}
