import "./headers.css"
import {doctorlist} from "./doctorlist.js"
import {CardGiverDoctor,Get_speciality,Locationgiver} from "./doctorlistmapper.jsx"

import {useState,useEffect} from "react";

function Body(){

    const [doctors,setDoctor]=useState([])

    useEffect( ()=>
        {
            doctorlist().then(data => setDoctor(data)).catch(Error => console.log(Error));

        },[]);






    return (
        <>
            <center>
                <br/>
                <div className="TextClass">
    <h1>Find the right doctor</h1>
    <h3>Search by name, specialty or area, then pick a time that suits you.</h3>
                    {/*<br/>*/}
                    {/*<br/>*/}
                    {/*<br/>*/}
                    </div>
                </center>
            <br/>
                <div className="forms">
                    <div className="labelclass">
                    <label>Doctor Name</label>

                   <label>Speciality</label>

                    <label>Area</label>
                        </div>
                    <br/>
                    <form className="mainform">
                        <p></p>
                   <input type="text" className="inputform"/>

                        <select className="inputform">
                            <Get_speciality doctors={doctors}/>
                        </select>

                        <select className="inputform">
                               <Locationgiver doctors={doctors}/>
                        </select>

                        <button type="submit" className="button">Search🔍</button>
                    </form>
                </div>

            <div className="DoctorsMain">

<h2>{doctors.length} Doctors Found</h2>
         < CardGiverDoctor doctors={doctors}/>
            </div>
        </>
)
}
export {Body}