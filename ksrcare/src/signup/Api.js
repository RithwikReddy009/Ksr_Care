import {API_BASE_URL} from "../utils/api.js"

async function APIfetch(name,username,password){

    let res=await fetch(`${API_BASE_URL}/login/sign_up`,
        {method:"post",
             headers:{"content-type":"application/json"},
             body:JSON.stringify({Name:name,UserName:username,password_hash:password})
        })

    if(!res.ok) {
        if (res.status === 409) {
            const messageElement=document.querySelector(".userExistsmsg")
            if(messageElement){
                messageElement.textContent="That username is already taken."
            }
            throw new Error("UserNameExists")
        }
        throw new Error("Unable to create account")
    }

     return res.json()








}


export {APIfetch}