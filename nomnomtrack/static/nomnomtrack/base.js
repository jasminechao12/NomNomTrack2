// Search friends Bar

// Inspiration from https://www.w3schools.com/howto/howto_js_filter_lists.asp
function searchFriends() {
    const input = document.getElementById("search-friends");
    const filter = input.value.toUpperCase();
    const ul = document.getElementById("profile-list");
    const li = ul.getElementsByTagName("li");

    let hasVisible = false;
    for (let i = 0; i < li.length; i++) {
    const a = li[i].getElementsByTagName("a")[0];
    const txtValue = a.textContent || a.innerText;
    if (txtValue.toUpperCase().includes(filter)) {
        li[i].style.display = "";
        hasVisible = true;
    } else {
        li[i].style.display = "none";
    }
    }

    // Show or hide the dropdown based on results
    ul.style.display = hasVisible && filter ? "block" : "none";
}
