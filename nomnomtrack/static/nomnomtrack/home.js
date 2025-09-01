"use strict"

// Sends a new request to update the post list
function getList() {
    let xhr = new XMLHttpRequest()
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return
        updatePage(xhr)
    }

    xhr.open("GET", "/get-food", true)
    xhr.send()
}


function updatePage(xhr) {
    if (xhr.status === 200) {
        let response = JSON.parse(xhr.responseText)
        updateList(response)
        return
    }

    if (xhr.status === 0) {
        displayError("Cannot connect to server")
        return
    }


    if (!xhr.getResponseHeader('content-type') === 'application/json') {
        displayError(`Received status = ${xhr.status}`)
        return
    }

    let response = JSON.parse(xhr.responseText)
    if (response.hasOwnProperty('error')) {
        displayError(response.error)
        return
    }

    displayError(response)
}

function displayError(message) {
    let errorElement = document.getElementById("error")
    errorElement.innerHTML = message
}

function updateList(items) {
    let breakfast_list = document.getElementById("breakfast-list")
    while (breakfast_list.hasChildNodes()) {
        breakfast_list.firstChild.remove()
    }
    let lunch_list = document.getElementById("lunch-list")
    while (lunch_list.hasChildNodes()) {
        lunch_list.firstChild.remove()
    }
    let dinner_list = document.getElementById("dinner-list")
    while (dinner_list.hasChildNodes()) {
        dinner_list.firstChild.remove()
    }
    let snack_list = document.getElementById("snack-list")
    while (snack_list.hasChildNodes()) {
        snack_list.firstChild.remove()
    }

    let calories_today = document.getElementById("calories_today");
    calories_today.textContent = 0;

    items.forEach(item => {
        const today = new Date().toISOString().split('T')[0];

        if (item.date === today) {
            // Breakfast
            if (item.meal === "breakfast") {
                let breakfastElement = makeFoodItem(item);
                breakfast_list.append(breakfastElement);
            } 
            // Lunch
            else if (item.meal === "lunch") {
                let lunchElement = makeFoodItem(item);
                lunch_list.append(lunchElement);
            } 
            // Dinner
            else if (item.meal === "dinner") {
                let dinnerElement = makeFoodItem(item);
                dinner_list.append(dinnerElement);
            } 
            // Snack
            else if (item.meal === "snack") {
                let snackElement = makeFoodItem(item);
                snack_list.append(snackElement);
            } 
            else {
                displayError("None");
            }

            calories_today.textContent = (parseInt(calories_today.textContent) || 0) + (item.calories * item.quantity);
        }
    });
}

function makeFoodItem(item) {
    let element = document.createElement("li");
    let deleteButton = `<button class='btn btn-success mb-4' onclick='deleteFoodItem(${item.id})'>X</button>`
    let calories = item.calories * item.quantity
    element.innerHTML = `${deleteButton} ${sanitize(item.name)} — ${item.quantity} servings — ${calories} calories`;

    return element;
}

function sanitize(s) {
    // Be sure to replace ampersand first
    return s.replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
}

function addFoodItem(food, meal, quantity, solid_or_liquid) {
    displayError('');

    let xhr = new XMLHttpRequest();
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return;
        updatePage(xhr);
    };

    xhr.open("POST", "/add-food-item", true);
    xhr.setRequestHeader("Content-type", "application/x-www-form-urlencoded");

    let data = `food=${encodeURIComponent(food)}&meal=${encodeURIComponent(meal)}&quantity=${encodeURIComponent(quantity)}
                         &solid_or_liquid=${encodeURIComponent(solid_or_liquid)}&csrfmiddlewaretoken=${getCSRFToken()}`;
    xhr.send(data);
}


function deleteFoodItem(id) {
    let xhr = new XMLHttpRequest()
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return
        updatePage(xhr)
    }

    xhr.open("POST", "/delete-food-item", true)
    xhr.setRequestHeader("Content-type", "application/x-www-form-urlencoded")
    xhr.send(`id=${id}&csrfmiddlewaretoken=${getCSRFToken()}`)
}


function getCSRFToken() {
    let cookies = document.cookie.split(";")
    for (let i = 0; i < cookies.length; i++) {
        let c = cookies[i].trim()
        if (c.startsWith("csrftoken=")) {
            return c.substring("csrftoken=".length, c.length)
        }
    }
    return "unknown"
}