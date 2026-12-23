import "./auth.css"
import {SubmitHandler} from "./submit.jsx"
import {useState} from "react"
import {useNavigate,Link} from "react-router"

const portals={
    patient:{
        label:"Patient",
        eyebrow:"PATIENT PORTAL",
        title:"Sign in",
        description:"Sign in to find doctors, book appointments and manage your bookings.",
    },
    doctor:{
        label:"Doctor",
        eyebrow:"DOCTOR PORTAL",
        title:"Doctor sign in",
        description:"Sign in to view your appointment schedule.",
    },
    admin:{
        label:"Admin",
        eyebrow:"ADMIN PORTAL",
        title:"Admin sign in",
        description:"Sign in to manage doctors and onboard hospital staff.",
    },
}

const portalPaths={
    patient:"/loginpage",
    doctor:"/doctor/login",
    admin:"/admin/login",
}

function MainPage({role="patient"}){

    const [status,setStatus]=useState("idle")
    const navigation=useNavigate()
    const portal=portals[role]||portals.patient

    return (
        <main className="authPage">
            <section className="authBrand">
                <Link className="authLogo" to="/">KsrCare</Link>
                <div className="authBrandContent">
                    <p className="authEyebrow">KSR CARE ACCESS</p>
                    <h1>Choose your<br/>sign-in portal.</h1>
                    <p className="authBrandDescription">Patient accounts can sign up. Doctor accounts are onboarded by the hospital admin.</p>
                    <nav className="authRoleCards" aria-label="Choose sign-in portal">
                        {Object.entries(portals).map(([portalRole,details])=>(
                            <Link
                                key={portalRole}
                                to={portalPaths[portalRole]}
                                className={`authRoleCard${role===portalRole?" authRoleCardActive":""}`}
                                aria-current={role===portalRole?"page":undefined}
                            >
                                <span className={`authRoleIcon authRoleIcon-${portalRole}`} aria-hidden="true">{details.label[0]}</span>
                                <span className="authRoleText">
                                    <strong>{details.label}</strong>
                                    <small>{portalRole==="patient"?"Create an account and book a slot.":portalRole==="doctor"?"Sign in with your hospital account.":"Manage the hospital and onboard doctors."}</small>
                                </span>
                            </Link>
                        ))}
                    </nav>
                </div>
            </section>
            <section className="authFormPanel">
                <div className="authFormCard">
                    <p className="authEyebrow">{portal.eyebrow}</p>
                    <h2>{portal.title}</h2>
                    <p className="authDescription">{portal.description}</p>
                    <form onSubmit={(e)=>SubmitHandler(e,setStatus,navigation,role)} autoComplete="on">
                        <label htmlFor="login-identifier">Email or username</label>
                        <input id="login-identifier" type="text" name="identifier" placeholder="Enter your email or username" required minLength="3" maxLength="254" autoComplete="username"/>
                        <label htmlFor="login-password">Password</label>
                        <input id="login-password" type="password" name="password" placeholder="Enter your password" required minLength="8" autoComplete="current-password"/>
                        {status==="fail"?<p className="authError" role="alert">Invalid username or password.</p>:null}
                        {status==="role-mismatch"?<p className="authError" role="alert">These credentials are not valid for this portal. Choose the correct sign-in option.</p>:null}
                        <button className="authSubmit" type="submit" disabled={status==="loading"}>{status==="loading"?"Signing in...":"Sign in"}</button>
                    </form>
                    {role==="patient"
                        ?<p className="authSwitch">New patient? <Link to="/signup">Create an account</Link></p>
                        :<p className="authSwitch">Staff accounts are created by the hospital. Contact your administrator if you need access.</p>}
                </div>
            </section>
        </main>
    )
}
export {MainPage}