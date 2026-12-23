import {APIfetch} from "./Api.js"

async function SubmitHandleSignup(e,setStatus){

    e.preventDefault()
    const form=new FormData(e.target)
    let name=form.get("name")
    let username=form.get("username")
    let email=form.get("email")
    let password=form.get("password")
    try{
      await APIfetch(name,username,email,password)
        setStatus(true)
    }
    catch(err){
        console.log("error",err)
        setStatus(false)

    }





}



export {SubmitHandleSignup}