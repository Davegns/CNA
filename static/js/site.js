(function () {
  "use strict";

  var search = document.querySelector(".header-search input");
  if (!search) return;

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && document.activeElement === search && search.value) {
      search.value = "";
      search.blur();
    }
  });
})();
