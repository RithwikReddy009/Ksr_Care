
import './App.css'
import {Body} from "./body.jsx"
import {Login} from "./loginpage/login.jsx";
import {Sign_up} from "./signup/signup.jsx";
import {BrowserRouter,Routes,Route} from "react-router"
import {DoctorSlots,MyBookings,BookingConfirmed} from "./pages/PatientPages.jsx";
import {AdminDoctors,AdminOnboardDoctor,DoctorSchedule} from "./pages/StaffPages.jsx";
import {RoleRoute} from "./RoleRoute.jsx";

function App() {


  return (
    <>
        <BrowserRouter>
            <Routes>
               <Route path="/" element={<Body/>}></Route>
               <Route path="/loginpage" element={<Login role="patient"/>}></Route>
               <Route path="/doctor/login" element={<Login role="doctor"/>}></Route>
               <Route path="/admin/login" element={<Login role="admin"/>}></Route>
            <Route path="/signup" element={<Sign_up/>}></Route>
                <Route path="/findDoctors" element={<Body/>}></Route>
               <Route path="/find-doctor" element={<Body/>}></Route>
               <Route path="/doctors/:doctorId" element={<RoleRoute role="patient"><DoctorSlots/></RoleRoute>}></Route>
               <Route path="/my-bookings" element={<RoleRoute role="patient"><MyBookings/></RoleRoute>}></Route>
               <Route path="/booking-confirmed" element={<RoleRoute role="patient"><BookingConfirmed/></RoleRoute>}></Route>
               <Route path="/doctor/schedule" element={<RoleRoute role="doctor" redirectTo="/doctor/login"><DoctorSchedule/></RoleRoute>}></Route>
               <Route path="/admin/doctors/onboard" element={<RoleRoute role="admin" redirectTo="/admin/login"><AdminOnboardDoctor/></RoleRoute>}></Route>
               <Route path="/admin/doctors" element={<RoleRoute role="admin" redirectTo="/admin/login"><AdminDoctors/></RoleRoute>}></Route>

            </Routes>


        </BrowserRouter>
    </>
  )
}

export default App
