// Monthly Sales Chart

const salesCtx = document.getElementById("salesChart");

new Chart(salesCtx, {

    type: "line",

    data: {

        labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],

        datasets: [{

            label: "Sales Revenue",

            data: [2100000, 2450000, 2700000, 2950000, 3300000, 3367230],

            borderColor: "#2563eb",

            backgroundColor: "rgba(37,99,235,0.2)",

            borderWidth: 3,

            fill: true,

            tension: 0.4

        }]

    },

    options: {

        responsive: true

    }

});



// Category Chart

const categoryCtx = document.getElementById("categoryChart");

new Chart(categoryCtx, {

    type: "pie",

    data: {

        labels: [

            "Electronics",

            "Furniture",

            "Clothing",

            "Accessories"

        ],

        datasets: [{

            data: [

                45,

                25,

                18,

                12

            ],

            backgroundColor: [

                "#2563eb",

                "#16a34a",

                "#f59e0b",

                "#dc2626"

            ]

        }]

    },

    options: {

        responsive: true

    }

});



// Top Customers

const customerCtx = document.getElementById("customerChart");

new Chart(customerCtx, {

    type: "bar",

    data: {

        labels: [

            "ABC Traders",

            "Global Mart",

            "City Stores",

            "Vision Retail",

            "Prime Sales"

        ],

        datasets: [{

            label: "Revenue",

            data: [

                2500000,

                2200000,

                1800000,

                1500000,

                1200000

            ],

            backgroundColor: "#2563eb"

        }]

    },

    options: {

        responsive: true

    }

});