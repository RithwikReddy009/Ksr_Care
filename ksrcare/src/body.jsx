import "./find-doctor.css"
import "./headers.css"
import {doctorlist} from "./doctorlist.js"
import {CardGiverDoctor,Get_speciality,Locationgiver} from "./doctorlistmapper.jsx"
import {Header} from "./header.jsx"
import {useEffect,useState} from "react"

function Body(){
    const [doctors,setDoctor]=useState([])
    const [doctorName,setDoctorName]=useState("")
    const [specialty,setSpecialty]=useState("")
    const [area,setArea]=useState("")
    const [status,setStatus]=useState("loading")

    useEffect(()=>{
        doctorlist()
            .then((data)=>{
                setDoctor(data)
                setStatus("ready")
            })
            .catch((error)=>setStatus(error.message))
    },[])

    const username=localStorage.getItem("username")||""
    const filteredDoctors=doctors.filter((doctor)=>{
        const nameMatches=doctor.name.toLowerCase().includes(doctorName.trim().toLowerCase())
        const specialtyMatches=!specialty||doctor.specialty===specialty
        const areaMatches=!area||doctor.location===area
        return nameMatches&&specialtyMatches&&areaMatches
    })

    return (
        <div className="findPage">
            <Header username={username}/>
            <main>
                <section className="findHero">
                    <p className="findEyebrow">PATIENT SEARCH</p>
                    <h1>Find the right doctor</h1>
                    <p>Search by name, specialty or area, then pick a time that suits you.</p>
                </section>
                <section className="searchPanel">
                    <form className="findSearchForm" onSubmit={(event)=>event.preventDefault()}>
                        <label>
                            <span>Doctor name</span>
                            <input type="search" value={doctorName} onChange={(event)=>setDoctorName(event.target.value)} placeholder="e.g. Rao"/>
                        </label>
                        <label>
                            <span>Specialty</span>
                            <select value={specialty} onChange={(event)=>setSpecialty(event.target.value)}>
                                <option value="">Any specialty</option>
                                <Get_speciality doctors={doctors}/>
                            </select>
                        </label>
                        <label>
                            <span>Area</span>
                            <select value={area} onChange={(event)=>setArea(event.target.value)}>
                                <option value="">Any area</option>
                                <Locationgiver doctors={doctors}/>
                            </select>
                        </label>
                        <button type="submit" className="findSearchButton">Search <span aria-hidden="true">⌕</span></button>
                    </form>
                </section>
                <section className="doctorResults">
                    <div className="resultsHeading">
                        <p>{status==="loading"?"Loading doctors":`${filteredDoctors.length} ${filteredDoctors.length===1?"Doctor":"Doctors"} found`}</p>
                    </div>
                    {status==="loading"?<div className="doctorLoading">Loading available doctors...</div>:null}
                    {status!=="loading"&&status!=="ready"?<div className="doctorError"><strong>Unable to load doctors</strong><span>{status}</span></div>:null}
                    {status==="ready"&&filteredDoctors.length===0?<div className="doctorEmpty"><strong>No doctors match your search</strong><span>Try another name, specialty or area.</span></div>:null}
                    {status==="ready"&&filteredDoctors.length>0?<CardGiverDoctor doctors={filteredDoctors}/>:null}
                </section>
            </main>
        </div>
    )
}
export {Body}
