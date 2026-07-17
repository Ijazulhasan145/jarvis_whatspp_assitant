$(document).ready(function () {
  // Display Speak Message
  eel.expose(DisplayMessage);
  function DisplayMessage(message) {
    try {
      if ($(".siri-message li").length > 0) {
        $(".siri-message li:first").text(message);
      } else {
        $(".siri-message").text(message);
      }
      $(".siri-message").textillate("start");
      return true;
    } catch (e) {
      console.error("Error in DisplayMessage:", e);
      return null;
    }
  }

  eel.expose(ShowHood);
  function ShowHood() {
    try {
      $("#Oval").attr("hidden", false);
      $("#SiriWave").attr("hidden", true);
      return true;
    } catch (e) {
      console.error("Error in ShowHood:", e);
      return null;
    }
  }

  eel.expose(senderText);
  function senderText(message) {
    try {
      var chatBox = document.getElementById("chat-canvas-body");
      if (chatBox && message.trim() !== "") {
        chatBox.innerHTML += `<div class="row justify-content-end mb-4">
            <div class = "width-size">
            <div class="sender_message">${message}</div>
            </div>
        </div>`;
        chatBox.scrollTop = chatBox.scrollHeight;
      }
      return true;
    } catch (e) {
      console.error("Error in senderText:", e);
      return null;
    }
  }

  eel.expose(receiverText);
  function receiverText(message) {
    try {
      var chatBox = document.getElementById("chat-canvas-body");
      if (chatBox && message.trim() !== "") {
        chatBox.innerHTML += `<div class="row justify-content-start mb-4">
            <div class = "width-size">
            <div class="receiver_message">${message}</div>
            </div>
        </div>`;
        // Scroll to the bottom of the chat box
        chatBox.scrollTop = chatBox.scrollHeight;
      }
      return true;
    } catch (e) {
      console.error("Error in receiverText:", e);
      return null;
    }
  }

  eel.expose(hideLoader);
  function hideLoader() {
    try {
      $("#Loader").attr("hidden", true);
      $("#FaceAuth").attr("hidden", false);
      return true;
    } catch (e) {
      console.error("Error in hideLoader:", e);
      return null;
    }
  }

  // Hide Face auth and display Face Auth success animation
  eel.expose(hideFaceAuth);
  function hideFaceAuth() {
    try {
      $("#FaceAuth").attr("hidden", true);
      $("#FaceAuthSuccess").attr("hidden", false);
      return true;
    } catch (e) {
      console.error("Error in hideFaceAuth:", e);
      return null;
    }
  }

  // Hide success and display
  eel.expose(hideFaceAuthSuccess);
  function hideFaceAuthSuccess() {
    try {
      $("#FaceAuthSuccess").attr("hidden", true);
      $("#HelloGreet").attr("hidden", false);
      return true;
    } catch (e) {
      console.error("Error in hideFaceAuthSuccess:", e);
      return null;
    }
  }

  // Hide Start Page and display blob
  eel.expose(hideStart);
  function hideStart() {
    try {
      $("#Start").attr("hidden", true);
      setTimeout(function () {
        $("#Oval").addClass("animate__animated animate__zoomIn");
      }, 1000);
      setTimeout(function () {
        $("#Oval").attr("hidden", false);
      }, 1000);
      return true;
    } catch (e) {
      console.error("Error in hideStart:", e);
      return null;
    }
  }
});
