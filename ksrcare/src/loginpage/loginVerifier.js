
import {API_BASE_URL} from "../utils/api.js"

async function LoginVerfied(username,password){

    let res=await fetch(`${API_BASE_URL}/login/login`,{
        method:"post",
        headers:{"content-type":"application/json"},
        body:JSON.stringify({username:username,password:password})
    })

    if (!res.ok){
        throw new Error("SomeThing Went Wrong Please Try Again Later")
    }

    return await res.json()



}
export {LoginVerfied}