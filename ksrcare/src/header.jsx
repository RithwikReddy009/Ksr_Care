
import "./headers.css"

import {Link,NavLink} from "react-router"
import {getRole,getToken,clearSession} from "./utils/api.js"
import {useNavigate} from "react-router"

function Header({username}){
    const role=getRole()
    const navigate=useNavigate()
    const storedUsername=localStorage.getItem("username")
    const signedIn=Boolean(getToken())
    const displayUsername=username||storedUsername
    const initials=displayUsername
        ?displayUsername.split(/[\s_-]+/).filter(Boolean).slice(0,2).map((word)=>word[0]).join("").toUpperCase()
        :"RK"
    const logout=()=>{
        clearSession()
        navigate("/loginpage")
    }
    return (
        <header className="Header">
            <div className="headerInner">
                <Link className="brandLockup" to="/">
                    <span className="brandMark">+</span>
                    <span className="brandName">KSR Care</span>
                </Link>

                <nav className="headerNav" aria-label="Primary navigation">
                    {(role==="patient"||(!role&&!signedIn))?<NavLink to="/findDoctors">Find a doctor</NavLink>:null}
                    {role==="patient"?<NavLink to="/my-bookings">My bookings</NavLink>:null}
                    {role==="doctor"?<>
                        <NavLink to="/doctor/schedule">Today's schedule</NavLink>
                    </>:null}
                    {role==="admin"?<>
                        <NavLink to="/admin/doctors">Doctors</NavLink>
                        <NavLink to="/admin/doctors/onboard">Onboard doctor</NavLink>
                    </>:null}
                </nav>

                <div className="headerActions">
                    {signedIn?<>
                        <div className="headerAvatar" title={displayUsername}>{initials}</div>
                        <span className="headerUsername">{displayUsername}</span>
                        <button type="button" className="headerSignout" onClick={logout} aria-label="Sign out" title="Sign out">↪</button>
                    </>:<Link className="headerSignIn" to="/loginpage">Sign in</Link>}
                </div>
            </div>
        </header>
    )
}

Header.defaultProps={
    username:"Guest"
}

export {Header}
