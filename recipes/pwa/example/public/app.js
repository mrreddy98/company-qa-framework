const button = document.getElementById("update");

function offerUpdate(worker) {
  button.hidden = false;
  button.onclick = () => {
    // Reload only after the user agreed, so nobody loses what they were typing.
    navigator.serviceWorker.addEventListener("controllerchange", () => location.reload());
    worker.postMessage("activate");
  };
}

async function start() {
  const registration = await navigator.serviceWorker.register("/sw.js");
  if (registration.waiting) offerUpdate(registration.waiting);
  registration.addEventListener("updatefound", () => {
    const worker = registration.installing;
    worker.addEventListener("statechange", () => {
      // Without a controller this is the first visit, not an update.
      if (worker.state === "installed" && navigator.serviceWorker.controller) offerUpdate(worker);
    });
  });
}

if ("serviceWorker" in navigator) start();
