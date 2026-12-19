import "./doctorlist.css"
import Given from "./utils/avatar.js"
function Doctorgrids({name,speciality,city}){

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
                       <button>View Slots➡</button>
                   </div>

          </div>

          </div>

      </>
  )
  }
export default Doctorgrids