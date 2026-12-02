const profileForm =
    document.getElementById(
        "profileForm"
    );


profileForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const phone =
            document.getElementById(
                "phone"
            ).value;


        const city =
            document.getElementById(
                "city"
            ).value;


        const state =
            document.getElementById(
                "state"
            ).value;


        try {

            const response =
                await fetch(
                    "/users/profile",
                    {
                        method: "PUT",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify(
                            {
                                phone: phone,
                                city: city,
                                state: state
                            }
                        )
                    }
                );


            const data =
                await response.json();


            if (!response.ok) {

                alert(
                    data.detail ||
                    "Unable to update profile"
                );

                return;
            }


            window.location.href =
                "/dashboard";


        } catch (error) {

            console.error(error);

            alert(
                "Something went wrong"
            );

        }

    }
);