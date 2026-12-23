import {LoginVerfied} from "./loginVerifier.js";

async function SubmitHandler(e,setStatus,navigation,expectedRole){


    e.preventDefault()
    setStatus("loading")
    const form=new FormData(e.target)
    const identifier=form.get("identifier")
    const password=form.get("password")
    try{
        const response=await LoginVerfied(identifier,password)
        if(response.role!==expectedRole){
            setStatus("role-mismatch")
            return
        }

        localStorage.setItem("token",response.access_token)
        localStorage.setItem("username",response.username||identifier)
        localStorage.setItem("role",response.role)
        setStatus("success")
        navigation(response.role==="doctor"?"/doctor/schedule":response.role==="admin"?"/admin/doctors/onboard":"/")
    }catch{
        setStatus("fail")
    }






}

export {SubmitHandler}