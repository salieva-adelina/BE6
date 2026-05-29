(function () {
  const log = document.getElementById("log");
  function write(message) {
    console.log(message);
    if (log) log.textContent += message + "
";
  }

  const source = new EventSource("/api/v1/events/products");

  source.onopen = function () {
    write("[SSE] connected");
  };

  source.addEventListener("product_updated", function (event) {
    write("[SSE] product update: " + event.data);
  });

  source.onerror = function () {
    write("[SSE] error or reconnecting");
  };
})();
