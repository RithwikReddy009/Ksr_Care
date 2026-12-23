import {SubmitHandleSignup} from "./submit.jsx"
import {useState} from "react"
import {Link} from "react-router"
import "../loginpage/auth.css"

function SignupForms(){

    const [SignupStatus,SetStatus]=useState(false)
    return (
        <main className="authPage">
            <section className="authBrand">
                <Link className="authLogo" to="/">KsrCare</Link>
                <div className="authBrandContent">
                    <p className="authEyebrow">PATIENT ACCOUNT</p>
                    <h1>Book care.<br/>Save your time.</h1>
                    <p>Create an account once, then find doctors and manage all your appointments.</p>
                </div>
            </section>
            <section className="authFormPanel">
                <div className="authFormCard">
                    {SignupStatus===false?<>
                        <p className="authEyebrow">NEW ACCOUNT</p>
                        <h2>Create account</h2>
                        <p className="authDescription">Enter your details to get a patient account.</p>
                        <form onSubmit={(e)=>SubmitHandleSignup(e,SetStatus)}>
                            <label htmlFor="signup-name">Full name</label>
                            <input id="signup-name" type="text" name="name" placeholder="Your full name" required minLength="2"/>
                            <label htmlFor="signup-username">Username</label>
                            <input id="signup-username" type="text" name="username" placeholder="Choose a username" required minLength="3" autoComplete="username"/>
                            <label htmlFor="signup-email">Email</label>
                            <input id="signup-email" type="email" name="email" placeholder="you@example.com" required maxLength="254" autoComplete="email"/>
                            <label htmlFor="signup-password">Password</label>
                            <input id="signup-password" type="password" name="password" placeholder="At least 8 characters" required minLength="8" autoComplete="new-password"/>
                            <button className="authSubmit" type="submit">Create account</button>
                            <h3 className="authError userExistsmsg"></h3>
                        </form>
                        <p className="authSwitch">Already have an account? <Link to="/loginpage">Sign in</Link></p>
                    </>:<div className="signupSuccess"><div className="successIcon">✓</div><p className="authEyebrow">ACCOUNT CREATED</p><h2>Your account is ready</h2><p>Sign in with your username or email to book appointments.</p><Link className="authSubmit" to="/loginpage">Sign in</Link></div>}
                </div>
            </section>
        </main>
    )



}

export {SignupForms}