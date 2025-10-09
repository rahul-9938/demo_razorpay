$(document).ready(function () {
    
      // Register user
    $("#signup_btn").click(function (e) {
        e.preventDefault();
        console.log("📝 Signing up...");
        $.ajax({
            url: "/account/register_view/",
            type: "POST",
            data: {
                first_name: $("#first_name").val(),
                last_name: $("#last_name").val(),
                username: $("#username").val(),
                email: $("#email").val(),
                password: $("#password").val(),
                confirm_password: $("#confirm_password").val(),
                role: $("#role").val(),
                csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val()
            },
            success: function (response) {
                console.log("Success:", response);
                $("#message").html(
                    `<div class="alert alert-success">${response.message}</div>`
                );
                setTimeout(() => {
                    window.location.href = response.redirect_url;
                }, 2000);
            },
            error: function (xhr) {
                console.error("Error Response:", xhr);
                const errorMsg = "Something went wrong.";
                $("#message").html(`<div class="alert alert-danger">${errorMsg}</div>`);
            }
        });
    });

    $("#login-btn").click(function (e) {
        e.preventDefault();
        const email = $("#email").val().trim();
        const password = $("#password").val().trim();
        const csrfToken = $("input[name=csrfmiddlewaretoken]").val();

        if (!email || !password) {
        alert("Please enter both email and password.");
        return;
        }
        $("#login-btn").prop("disabled", true);

        $.ajax({
        url: "/account/login_view/",
        method: "POST",
        data: {
            email: email,
            password: password,
            csrfmiddlewaretoken: csrfToken
        },
        success: function (response) {
            if (response.status === "success") {
            console.log("Login successful!");
            window.location.href = response.redirect_url;           // Redirect to dashboard
            } else {
            alert("Login failed: " + response.message);
            $("#login-btn").prop("disabled", false);
            }
        },
        error: function (xhr) {
            console.error("Login request failed:", xhr.responseText);
            $("#login-btn").prop("disabled", false);
        }
        });
    });

    $('#pay-button').click(function (event) {
        event.preventDefault();
        const amount = $('#amount').val();
    
        if (!amount || amount <= 0) {
          alert('Please enter a valid amount.');
          return;
        }

        console.log("Amount: ", amount);
        console.log("CSRF Token: ", $('input[name="csrfmiddlewaretoken"]').val());
    
        // AJAX request to create an order
        $.ajax({
            url: '/payment/create-order/',
            type: 'POST',
            data: {
                amount: amount,
                csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val() // Include CSRF token
            },
            success: function (data) {
                console.log("API Response: ", data);  // Check response in console

                const options = {
                    key: data.key,
                    amount: data.amount,
                    order_id: data.order_id, // Use the order_id returned from the server
                    currency: 'INR',
                    name: 'BuyBook Payments',
                    description: 'Payment for your order',
                    
                    handler: function (response) {
                        alert("Payment Successful! Payment ID: " + response.razorpay_payment_id);
                        console.log("Payment Response: ", response); 

                        // Sending the payment details to your server for verification
                        $.ajax({
                            url: '/payment/verify-payment/',
                            type: 'POST',
                            data: {
                                razorpay_order_id: response.razorpay_order_id,
                                razorpay_payment_id: response.razorpay_payment_id,
                                razorpay_signature: response.razorpay_signature,
                                csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val()
                            },
                            success: function (verificationResponse) {
                                if (verificationResponse.success) {
                                    alert("Payment verified successfully!");
                                } else {
                                    alert("Payment verification failed: " + verificationResponse.error);
                                }
                            },
                            error: function (error) {
                                alert("Error verifying payment.");
                                console.error(error);
                            }
                        });
                    }
                };

                const rzp = new Razorpay(options);
                rzp.open();
            },
            error: function (error) {
                console.error('Order creation error:', error);
                alert('Error creating order.');
            }
        });
    });

});

