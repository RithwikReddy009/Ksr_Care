

import {apiFetch} from "./utils/api.js"

async function doctorlist(){
    let res=await apiFetch("/doctors/getAlldoctors")
    return res
}

export  {doctorlist}