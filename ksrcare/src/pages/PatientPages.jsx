import {useEffect,useState} from "react"
import {useNavigate,useParams} from "react-router"
import {Header} from "../header.jsx"
import {apiFetch} from "../utils/api.js"
import "./slot-page.css"
import "./my-bookings.css"
import "./booking-confirmed.css"

const BOOKING_PAGE_LOADED_AT=new Date().getTime()
const CHANGE_NOTICE_MS=30*60*1000

export function DoctorSlots(){
    const {doctorId}=useParams()
    const navigate=useNavigate()
    const [doctor,setDoctor]=useState(null)
    const [selectedDate,setSelectedDate]=useState(new Date().toISOString().slice(0,10))
    const [slots,setSlots]=useState([])
    const [selectedSlot,setSelectedSlot]=useState("")
    const [reason,setReason]=useState("")
    const [status,setStatus]=useState("idle")

    useEffect(()=>{
        apiFetch("/doctors/getAlldoctors")
            .then((doctors)=>setDoctor(doctors.find((item)=>item.id===Number(doctorId))))
            .catch((error)=>setStatus(error.message))
    },[doctorId])

    useEffect(()=>{
        apiFetch(`/appointments/slots/${doctorId}?date=${selectedDate}`)
            .then((result)=>setSlots(result))
            .catch((error)=>setStatus(error.message))
    },[doctorId,selectedDate])

    function changeDate(event){
        setStatus("idle")
        setSelectedSlot("")
        setSelectedDate(event.target.value)
    }

    async function confirmBooking(){
        try{
            setStatus("booking")
            await apiFetch("/appointments/book",{
                method:"POST",
                body:JSON.stringify({doctor_id:Number(doctorId),starts_at:selectedSlot,reason:reason.trim()}),
            })
            navigate("/booking-confirmed",{state:{doctor,selectedSlot}})
        }catch(error){
            setStatus(error.message)
        }
    }

    const formattedDate=new Date(`${selectedDate}T12:00:00`).toLocaleDateString("en-US",{
        weekday:"long",
        day:"numeric",
        month:"long",
        year:"numeric",
    })

    return (
        <div className="slotPage">
            <Header username={localStorage.getItem("username")||"Guest"} />
            <main className="slotMain">
                <div className="slotTopbar">
                    <button className="slotBack" type="button" onClick={()=>navigate(-1)}>← <span>Back</span></button>
                    <div className="slotSteps" aria-label="Booking steps">
                        <span className="complete">Find a doctor</span>
                        <i/>
                        <strong>Pick a slot</strong>
                        <i/>
                        <span>Confirmed</span>
                    </div>
                </div>

                <div className="slotLayout">
                    <section className="slotDoctorCard">
                        <div className="slotDoctorAvatar">
                            {doctor?.name?.split(" ").map((word)=>word[0]).join("").slice(0,2)||"DR"}
                        </div>
                        <div>
                            <h1>{doctor?.name||"Doctor"}</h1>
                            <p>{doctor?.specialty}</p>
                        </div>
                        <div className="slotLocations">
                            {doctor?.location?<span>{doctor.location}</span>:null}
                        </div>
                    </section>

                    <section className="slotPickerCard">
                        <div className="slotPickerHeader">
                            <div>
                                <p>Available times</p>
                                <h2>{formattedDate}</h2>
                            </div>
                            <label className="dateControl" htmlFor="appointment-date">
                                <span>Choose date</span>
                                <input id="appointment-date" type="date" min={new Date().toISOString().slice(0,10)} value={selectedDate} onChange={changeDate}/>
                            </label>
                        </div>

                        <div className="slotLegend">
                            <span><i className="openDot"/>Open</span>
                            <span><i className="selectedDot"/>Selected</span>
                            <span><i className="bookedDot"/>Booked</span>
                        </div>

                        {status==="booking"?<div className="slotLoading">Loading slots...</div>:null}
                        {slots.length>0?<div className="slotGrid">
                            {slots.map((slot)=>{
                                const label=new Date(slot.starts_at).toLocaleTimeString("en-US",{hour:"2-digit",minute:"2-digit"})
                                return (
                                    <button
                                        key={slot.starts_at}
                                        type="button"
                                        disabled={!slot.available}
                                        className={selectedSlot===slot.starts_at?"slotButton selected":slot.available?"slotButton":"slotButton booked"}
                                        onClick={()=>setSelectedSlot(slot.starts_at)}
                                    >
                                        {label}
                                    </button>
                                )
                            })}
                        </div>:<div className="slotEmpty">
                            <strong>No working hours for this date</strong>
                            <span>Choose another date to see available 20-minute slots.</span>
                        </div>}
                        {status&&status!=="idle"&&status!=="booking"?<p className="slotError">{status}</p>:null}
                    </section>

                    <aside className="bookingSummaryCard">
                        <p className="bookingSummaryEyebrow">YOUR BOOKING</p>
                        <div className="bookingDoctor">
                            <div className="bookingMiniAvatar">
                                {doctor?.name?.split(" ").map((word)=>word[0]).join("").slice(0,2)||"DR"}
                            </div>
                            <div>
                                <strong>{doctor?.name||"Doctor"}</strong>
                                <span>{doctor?.specialty}</span>
                            </div>
                        </div>
                        <div className="bookingDetail">
                            <span>Date</span>
                            <strong>{formattedDate}</strong>
                        </div>
                        <div className="bookingDetail">
                            <span>Time</span>
                            <strong>{selectedSlot?`${new Date(selectedSlot).toLocaleTimeString("en-US",{hour:"2-digit",minute:"2-digit"})} · 20 minutes`:"Choose a time"}</strong>
                        </div>
                        <label className="bookingReason">
                            <span>Reason for visit</span>
                            <textarea
                                value={reason}
                                onChange={(event)=>setReason(event.target.value)}
                                placeholder="Briefly describe the reason for your visit"
                                minLength={3}
                                maxLength={500}
                                rows={3}
                                required
                            />
                            <small>{reason.length}/500</small>
                        </label>
                        <button className="confirmBookingButton" type="button" disabled={!selectedSlot||reason.trim().length<3||status==="booking"} onClick={confirmBooking}>
                            {status==="booking"?"Confirming...":"Confirm booking"}
                        </button>
                        <p className="bookingHint">You can reschedule or cancel this booking later from My bookings.</p>
                    </aside>
                </div>
            </main>
        </div>
    )
}

export function BookingConfirmed(){
    const navigate=useNavigate()
    return (
        <div className="bookingConfirmedPage">
            <Header username={localStorage.getItem("username")||"Guest"} />
            <main className="bookingConfirmedMain">
                <div className="bookingConfirmedCard">
                    <div className="bookingConfirmedIcon">✓</div>
                    <p className="bookingConfirmedEyebrow">BOOKING CONFIRMED</p>
                    <h1>Your slot is held for you</h1>
                    <p className="bookingConfirmedText">Arrive at your booked time and skip the queue.</p>
                    <div className="bookingConfirmedActions">
                        <button className="viewBookingsButton" type="button" onClick={()=>navigate("/my-bookings")}>View my bookings</button>
                        <button className="findAnotherButton" type="button" onClick={()=>navigate("/findDoctors")}>Find another doctor</button>
                    </div>
                </div>
            </main>
        </div>
    )
}

export function MyBookings(){
    const [bookings,setBookings]=useState([])
    const [status,setStatus]=useState("loading")
    const [rescheduling,setRescheduling]=useState(null)
    const [slots,setSlots]=useState([])
    const [newSlot,setNewSlot]=useState("")
    const navigate=useNavigate()

    async function load(){
        try{
            setStatus("loading")
            setBookings(await apiFetch("/appointments/my"))
            setStatus("ready")
        }catch(error){
            setStatus(error.message)
        }
    }

    useEffect(()=>{
        apiFetch("/appointments/my")
            .then((result)=>{
                setBookings(result)
                setStatus("ready")
            })
            .catch((error)=>setStatus(error.message))
    },[])

    async function cancelAppointment(id){
        if(!window.confirm("Cancel this appointment?"))return
        try{
            await apiFetch(`/appointments/${id}`,{method:"DELETE"})
            await load()
        }catch(error){
            setStatus(error.message)
        }
    }

    async function openReschedule(booking){
        setRescheduling(booking)
        setNewSlot("")
        const date=new Date(booking.start).toISOString().slice(0,10)
        try{
            const doctor=await apiFetch("/doctors/getAlldoctors")
            const match=doctor.find((item)=>item.name===booking.DoctorName)
            if(match){
                setSlots(await apiFetch(`/appointments/slots/${match.id}?date=${date}`))
            }
        }catch(error){
            setStatus(error.message)
        }
    }

    async function saveReschedule(){
        try{
            await apiFetch(`/appointments/${rescheduling.appointmentID}/reschedule`,{
                method:"PATCH",
                body:JSON.stringify({starts_at:newSlot}),
            })
            setRescheduling(null)
            await load()
        }catch(error){
            setStatus(error.message)
        }
    }

    return (
        <div className="bookingsPage">
            <Header username={localStorage.getItem("username")||"Guest"} />
            <main className="bookingsMain">
                <div className="bookingsHeading">
                    <div><p className="bookingsEyebrow">PATIENT</p><h1>My bookings</h1></div>
                    <button className="bookAnotherButton" type="button" onClick={()=>navigate("/findDoctors")}>Book another</button>
                </div>
                {status==="loading"?<p className="bookingsLoading">Loading bookings...</p>:null}
                {status!=="loading"&&status!=="ready"?<p className="bookingsError">{status}</p>:null}
                <div className="bookingsList">
                    {bookings.map((booking)=>{
                        const date=new Date(booking.start)
                        const finished=date.getTime()<BOOKING_PAGE_LOADED_AT
                        const canChange=!finished&&date.getTime()-BOOKING_PAGE_LOADED_AT>=CHANGE_NOTICE_MS
                        return (
                            <article className={finished?"bookingCard finished":"bookingCard"} key={booking.appointmentID}>
                                <div className="dateBadge"><span>{date.toLocaleDateString([],{month:"short"}).toUpperCase()}</span><strong>{date.getDate()}</strong></div>
                                <div className="bookingIdentity"><div className="doctorAvatar small">{booking.DoctorName.split(" ").map((word)=>word[0]).join("").slice(0,2)}</div><div><h3>{booking.DoctorName}</h3><p>{booking.specialty}</p></div></div>
                                <div className="bookingTime"><span>{date.toLocaleDateString([],{weekday:"short"})}</span><strong>{date.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}</strong></div>
                                <div className="bookingActions">
                                    <button type="button" disabled={!canChange} title={canChange?"Reschedule this appointment":"Reschedule requires at least 30 minutes notice"} onClick={()=>openReschedule(booking)}>Reschedule</button>
                                    <button type="button" className="dangerLink" disabled={!canChange} title={canChange?"Cancel this appointment":"Cancellation requires at least 30 minutes notice"} onClick={()=>cancelAppointment(booking.appointmentID)}>Cancel</button>
                                </div>
                            </article>
                        )
                    })}
                    {status==="ready"&&bookings.length===0?<div className="emptyState"><h2>No upcoming appointments</h2><p>Find a doctor and book a time that works for you.</p></div>:null}
                </div>
            </main>
            {rescheduling?<div className="rescheduleBackdrop" role="presentation" onMouseDown={()=>setRescheduling(null)}>
                <section className="rescheduleModal" role="dialog" aria-modal="true" aria-label="Reschedule appointment" onMouseDown={(event)=>event.stopPropagation()}>
                    <p className="rescheduleEyebrow">RESCHEDULE</p>
                    <h2>Choose a new time</h2>
                    <p className="rescheduleDoctor">{rescheduling.DoctorName} · {rescheduling.specialty}</p>
                    <div className="rescheduleSlots">
                        {slots.filter((slot)=>slot.available).map((slot)=>{
                            const label=new Date(slot.starts_at).toLocaleTimeString("en-US",{hour:"2-digit",minute:"2-digit"})
                            return (
                                <button
                                    type="button"
                                    key={slot.starts_at}
                                    className={newSlot===slot.starts_at?"rescheduleSlot selected":"rescheduleSlot"}
                                    onClick={()=>setNewSlot(slot.starts_at)}
                                >
                                    {label}
                                </button>
                            )
                        })}
                    </div>
                    {slots.filter((slot)=>slot.available).length===0?<p className="rescheduleEmpty">No open slots are available.</p>:null}
                    <div className="rescheduleActions">
                        <button className="rescheduleClose" type="button" onClick={()=>setRescheduling(null)}>Close</button>
                        <button className="rescheduleSave" type="button" disabled={!newSlot} onClick={saveReschedule}>Save</button>
                    </div>
                </section>
            </div>:null}
        </div>
    )
}
