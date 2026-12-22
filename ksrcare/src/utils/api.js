export const API_BASE_URL=import.meta.env.VITE_API_BASE_URL||"http://127.0.0.1:8001"

export function getToken(){
    return localStorage.getItem("token")
}

export function getRole(){
    return localStorage.getItem("role")||""
}

export function clearSession(){
    localStorage.removeItem("token")
    localStorage.removeItem("role")
    localStorage.removeItem("username")
}

export async function apiFetch(path,options={}){
    const token=getToken()
    const headers={
        "Content-Type":"application/json",
        ...(options.headers||{}),
    }
    if(token){
        headers.Authorization=`Bearer ${token}`
    }

    const response=await fetch(`${API_BASE_URL}${path}`,{
        ...options,
        headers,
    })

    if(response.status===401){
        clearSession()
    }

    if(!response.ok){
        let message="Something went wrong"
        try{
            const body=await response.json()
            message=body.detail||message
        }catch{
            // Use the fallback message for non-JSON responses.
        }
        throw new Error(typeof message==="string"?message:"Something went wrong")
    }

    if(response.status===204){
        return null
    }
    return response.json()
}
