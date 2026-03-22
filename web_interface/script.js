function transformCode() {

    const code = document.getElementById("cInput").value;

    fetch("/transpile", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ code: code })
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById("pyOutput").value = data.output;
    });

}

function clearFields() {

    document.getElementById("cInput").value = "";
    document.getElementById("pyOutput").value = "";

}


// TAB indentation support
const cInput = document.getElementById("cInput");

cInput.addEventListener("keydown", function(e) {

    if (e.key === "Tab") {

        e.preventDefault();

        const start = this.selectionStart;
        const end = this.selectionEnd;

        this.value =
            this.value.substring(0, start) +
            "    " +
            this.value.substring(end);

        this.selectionStart = this.selectionEnd = start + 4;
    }

});