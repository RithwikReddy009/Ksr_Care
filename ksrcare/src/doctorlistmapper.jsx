import Doctorgrids from "./Doctorsgrids.jsx"
import {GetSpecialitype,Getalllocations} from "./getallSpec.jsx"
function CardGiverDoctor({doctors}){
    return (

           <div>
               {
               doctors.map((doctors)=>(
               <Doctorgrids key={doctors.id}
                   name={doctors.name} speciality={doctors.specialty} city={doctors.location}/>
                   ))}




           </div>
    )
}


function Get_speciality({doctors}){

    return (
<div>
        {doctors.map(
            (doctor)=>(
                <GetSpecialitype key={doctor.id} speciality={doctor.specialty}/>))}


     </div>

)
}



function Locationgiver({doctors}){

    return (
           <div>
        {
            doctors.map((doctor)=>(
                <Getalllocations location={doctor.location}/>
            ))
        }
        </div>



    )

}
export {CardGiverDoctor,Get_speciality,Locationgiver}