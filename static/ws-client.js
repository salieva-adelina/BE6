(function () {
  const log = document.getElementById("log");
  function write(message) {
    console.log(message);
    if (log) log.textContent += message + "
";
  }

  const protocol = location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(`${protocol}://${location.host}/api/v1/ws/products`);

  socket.onopen = function () {
    write("[WebSocket] connected");
    socket.send("hello from browser echo-client");
  };

  socket.onmessage = function (event) {
    write("[WebSocket] product update: " + event.data);
  };

  socket.onclose = function () {
    write("[WebSocket] closed");
  };

  socket.onerror = function (error) {
    write("[WebSocket] error, see console");
    console.error(error);
  };
})();
