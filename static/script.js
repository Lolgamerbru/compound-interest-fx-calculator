// AI USE: Claude helped me to create the structure of the first const of labels and I continued creating the other ones, I also searched in Google how to create a Chart in JavaScript and
// Google AI mode gave me a basic concept of how to create it, so I could create mine

const ctx = document.getElementById("growthChart");

const labels = growthData.map(row => "Year " + row.year);
const contributed = growthData.map(row => row.contributed);
const interest = growthData.map(row => row.interest);

new Chart(ctx, {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {label: "Contributed (" + currencyCode + ")", data: contributed, backgroundColor: "#0b6e4f"},
            {label: "Interest (" + currencyCode + ")", data: interest, backgroundColor: "#1d4ed8"},
        ]
    },
    options: {
        scales: {
            x: {stacked: true},
            y: {stacked: true}
        }
    }
});
