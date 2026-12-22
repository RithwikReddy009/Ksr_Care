import {Navigate} from "react-router"
import {getRole,getToken} from "./utils/api.js"

export function RoleRoute({role,children,redirectTo="/signup"}){
    if(!getToken()){
        return <Navigate to={redirectTo} replace/>
    }
    if(role && getRole()!==role){
        return <Navigate to="/" replace/>
    }
    return children
}
