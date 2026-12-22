import {APIfetch} from "./Api.js"

async function SubmitHandleSignup(e,setStatus){

    e.preventDefault()
    const form=new FormData(e.target)
    console.log(form)
    let name=form.get("name")
    let username=form.get("username")
    let password=form.get("password")
    try{
      await APIfetch(name,username,password)
        setStatus(true)
    }
    catch(err){
        console.log("error",err)
        setStatus(false)

    }





}



export {SubmitHandleSignup}