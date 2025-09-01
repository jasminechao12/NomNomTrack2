"use strict"

// Sends a new request to update the pantry list
function getList() {
    let xhr = new XMLHttpRequest()
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return
        updatePage(xhr)
    }

    xhr.open("GET", "/get-pantry", true)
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
    let pantry_list = document.getElementById("pantry-list")
    while (pantry_list.hasChildNodes()) {
        pantry_list.firstChild.remove()
    }

    items.forEach(item => {
        let element = makeFoodItem(item);
        pantry_list.append(element);
    });
}

function makeFoodItem(item) {
    let element = document.createElement("li");

    let deleteButton = `<button class='btn btn-success mb-4' onclick='deletePantryItem(${item.id})'>X</button>`

    element.innerHTML = `${deleteButton} ${sanitize(item.name)}`;
    return element;
}

function sanitize(s) {
    // Be sure to replace ampersand first
    return s.replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
}

function addPantryItem(food) {
    displayError('')

    let xhr = new XMLHttpRequest()
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return
        updatePage(xhr)
    }

    xhr.open("POST", "/add-pantry-item", true)
    xhr.setRequestHeader("Content-type", "application/x-www-form-urlencoded")
    xhr.send(`food=${food}&csrfmiddlewaretoken=${getCSRFToken()}`)
}

function deletePantryItem(id) {
    let xhr = new XMLHttpRequest()
    xhr.onreadystatechange = function() {
        if (xhr.readyState !== 4) return
        updatePage(xhr)
    }

    xhr.open("POST", "/delete-pantry-item", true)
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