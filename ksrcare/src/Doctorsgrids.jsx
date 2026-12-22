import "./doctorlist.css"
import Given from "./utils/avatar.js"
import {useNavigate} from "react-router"
function Doctorgrids({id,name,speciality,city}){
  const navigate=useNavigate()

  return(
      <>
          <br/>
           <br/>
          <div className="MainClass">
           <div className="InsideMainClass">
              <div className="dr">
                  <div className="insidedr">
                      <h2>
                          {Given(name)}
                      </h2>

                  </div>
                  <h2>{name}</h2>
              </div>

               <div className="SmallWords">
               <h3 className="info">{speciality}</h3>
               <h3 className="info">{city}</h3>
</div>
               <div className="slots">
                       <button type="button" onClick={()=>navigate(`/doctors/${id}`)}>View Slots➡</button>
                   </div>

          </div>

          </div>

      </>
  )
  }
export default Doctorgrids