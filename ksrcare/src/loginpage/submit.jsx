import {LoginVerfied} from "./loginVerifier.js";

async function SubmitHandler(e,setStatus,navigation,expectedRole){


    e.preventDefault()
    setStatus("loading")
    const form=new FormData(e.target)
    const username=form.get("username")
    const password=form.get("password")
    try{
        const response=await LoginVerfied(username,password)
        if(response.role!==expectedRole){
            setStatus("role-mismatch")
            return
        }

        localStorage.setItem("token",response.access_token)
        localStorage.setItem("username",username)
        localStorage.setItem("role",response.role)
        setStatus("success")
        navigation(response.role==="doctor"?"/doctor/schedule":response.role==="admin"?"/admin/doctors/onboard":"/")
    }catch{
        setStatus("fail")
    }






}

export {SubmitHandler}