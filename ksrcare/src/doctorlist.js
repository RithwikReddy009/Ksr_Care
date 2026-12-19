



async function doctorlist(){
    let res=await fetch("http://127.0.0.1:8000/doctors/getAlldoctors")
    if (!res.ok){
        throw new Error("UNABLE TO CONNECT API ")
    }
    let data=await res.json()
    return data
}

export  {doctorlist}