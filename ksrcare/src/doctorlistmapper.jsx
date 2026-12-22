import Doctorgrids from "./Doctorsgrids.jsx"
import {GetSpecialitype,Getalllocations} from "./getallSpec.jsx"
function CardGiverDoctor({doctors}){
    return (

           <div>
               {
               doctors.map((doctors)=>(
               <Doctorgrids key={doctors.id}
                   id={doctors.id}
                   name={doctors.name} speciality={doctors.specialty} city={doctors.location}/>
                   ))}




           </div>
    )
}


function Get_speciality({doctors}){

    const specialties=[...new Set(doctors.map((doctor)=>doctor.specialty))]

    return (
<>
        {specialties.map((specialty)=>(
            <GetSpecialitype key={specialty} speciality={specialty}/>
        ))}
</>

)
}



function Locationgiver({doctors}){

    const locations=[...new Set(doctors.map((doctor)=>doctor.location))]

    return (
<>
        {locations.map((location)=>(
            <Getalllocations key={location} location={location}/>
        ))}
</>



    )

}
export {CardGiverDoctor,Get_speciality,Locationgiver}