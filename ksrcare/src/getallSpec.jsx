

function GetSpecialitype({speciality}){


    return (
    <option value={speciality}>{speciality}</option>)


}


function Getalllocations({location}){
    return (

        <option value={location}>{location}</option>

    )
}

export {GetSpecialitype,Getalllocations}