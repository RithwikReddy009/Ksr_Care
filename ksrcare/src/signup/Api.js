import {API_BASE_URL} from "../utils/api.js"

async function APIfetch(name,username,email,password){

    let res=await fetch(`${API_BASE_URL}/login/sign_up`,
        {method:"post",
             headers:{"content-type":"application/json"},
             body:JSON.stringify({Name:name,UserName:username,email:email,password_hash:password})
        })

    if(!res.ok) {
        if (res.status === 409) {
            const messageElement=document.querySelector(".userExistsmsg")
            if(messageElement){
                messageElement.textContent="That username or email is already in use."
            }
            throw new Error("UserNameExists")
        }
        throw new Error("Unable to create account")
    }

     return res.json()








}


export {APIfetch}