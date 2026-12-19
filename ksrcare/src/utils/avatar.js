

function Given(name){

    return name.replace("Dr","").trim().split(" ").map(word=>word[0]).join("").toUpperCase()
}

export default Given