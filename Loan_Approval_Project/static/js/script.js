document.addEventListener("DOMContentLoaded", function () {

    // ========================================================
    // THEME
    // ========================================================

    const themeToggle =
        document.getElementById("themeToggle");

    const themeIcon =
        document.getElementById("themeIcon");

    const savedTheme =
        localStorage.getItem("loanTheme");

    if (savedTheme === "dark") {

        document.body.classList.add("dark-mode");

        if (themeIcon) {

            themeIcon.className =
                "bi bi-sun";

        }

    }


    if (themeToggle) {

        themeToggle.addEventListener(
            "click",
            function () {

                document.body.classList.toggle(
                    "dark-mode"
                );

                const isDark =
                    document.body.classList.contains(
                        "dark-mode"
                    );

                localStorage.setItem(
                    "loanTheme",
                    isDark ? "dark" : "light"
                );


                if (themeIcon) {

                    themeIcon.className = isDark
                        ? "bi bi-sun"
                        : "bi bi-moon-stars";

                }

            }
        );

    }


    // ========================================================
    // PREDICTION FORM
    // ========================================================

    const form =
        document.getElementById(
            "predictionForm"
        );

    const income =
        document.getElementById(
            "income"
        );

    const loanAmount =
        document.getElementById(
            "loan_amount"
        );

    const ratioValue =
        document.getElementById(
            "ratioValue"
        );


    function updateRatio() {

        if (
            !income ||
            !loanAmount ||
            !ratioValue
        ) {

            return;

        }


        const incomeValue =
            parseFloat(income.value);

        const loanValue =
            parseFloat(loanAmount.value);


        if (
            incomeValue > 0 &&
            loanValue > 0
        ) {

            const ratio =
                loanValue / incomeValue;

            ratioValue.textContent =
                ratio.toFixed(2);

        } else {

            ratioValue.textContent =
                "--";

        }

    }


    if (income) {

        income.addEventListener(
            "input",
            updateRatio
        );

    }


    if (loanAmount) {

        loanAmount.addEventListener(
            "input",
            updateRatio
        );

    }


    // ========================================================
    // FORM VALIDATION
    // ========================================================

    if (form) {

        form.addEventListener(
            "submit",
            function (event) {

                const incomeValue =
                    parseFloat(income.value);

                const loanValue =
                    parseFloat(loanAmount.value);


                if (incomeValue <= 0) {

                    event.preventDefault();

                    alert(
                        "Income must be greater than zero."
                    );

                    income.focus();

                    return;

                }


                if (loanValue <= 0) {

                    event.preventDefault();

                    alert(
                        "Loan amount must be greater than zero."
                    );

                    loanAmount.focus();

                    return;

                }


                const loading =
                    document.getElementById(
                        "loadingOverlay"
                    );

                if (loading) {

                    loading.classList.add(
                        "show"
                    );

                }

            }
        );

    }


    // ========================================================
    // CARD ANIMATION
    // ========================================================

    const cards =
        document.querySelectorAll(
            ".prediction-card, .dashboard-stat, .chart-card"
        );


    cards.forEach(
        function (card) {

            card.addEventListener(
                "mousemove",
                function (event) {

                    const rect =
                        card.getBoundingClientRect();

                    const x =
                        event.clientX - rect.left;

                    const y =
                        event.clientY - rect.top;


                    const centerX =
                        rect.width / 2;

                    const centerY =
                        rect.height / 2;


                    const rotateX =
                        (y - centerY) / 40;

                    const rotateY =
                        (centerX - x) / 40;


                    card.style.transform =
                        `perspective(1000px)
                         rotateX(${rotateX}deg)
                         rotateY(${rotateY}deg)
                         translateY(-3px)`;

                }
            );


            card.addEventListener(
                "mouseleave",
                function () {

                    card.style.transform =
                        "";

                }
            );

        }
    );

});