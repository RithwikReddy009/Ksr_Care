
import "./headers.css"

function Header({username}){
    return (
        <header className="Header">
        <a href="app.jsx"> <h2>KsrCare</h2></a>
        <a href="FindDoctor.jsx"><h2>Find A Doctor</h2></a>
        <a href="mybokings.jsx"><h2>My Bookings</h2></a>
        <h2 id="username">{username}</h2>
      </header>
    )
}
export {Header}
