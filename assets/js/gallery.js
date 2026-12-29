(function () {
  "use strict";
  var gallery = document.querySelector("[data-gallery]");
  if (!gallery) return;

  var slides = Array.prototype.slice.call(gallery.querySelectorAll(".gallery-slide"));
  var thumbs = Array.prototype.slice.call(gallery.querySelectorAll(".gallery-thumb"));
  var status = gallery.querySelector(".gallery-status");
  var index = 0;
  var lightbox = null;

  function show(next) {
    if (!slides.length) return;
    index = (next + slides.length) % slides.length;
    slides.forEach(function (slide, i) {
      slide.classList.toggle("is-active", i === index);
    });
    thumbs.forEach(function (thumb, i) {
      thumb.classList.toggle("is-active", i === index);
      if (i === index) thumb.setAttribute("aria-current", "true");
      else thumb.removeAttribute("aria-current");
    });
    if (status) status.textContent = (index + 1) + " / " + slides.length;
  }

  function openLightbox(src, alt) {
    if (!lightbox) {
      lightbox = document.createElement("div");
      lightbox.className = "lightbox";
      lightbox.setAttribute("role", "dialog");
      lightbox.setAttribute("aria-modal", "true");
      lightbox.innerHTML = '<button type="button" class="lightbox-close" aria-label="Close enlarged image">Close</button><img alt="">';
      document.body.appendChild(lightbox);
      lightbox.querySelector(".lightbox-close").addEventListener("click", closeLightbox);
      lightbox.addEventListener("click", function (e) {
        if (e.target === lightbox) closeLightbox();
      });
    }
    var img = lightbox.querySelector("img");
    img.src = src;
    img.alt = alt || "";
    lightbox.hidden = false;
    lightbox.querySelector(".lightbox-close").focus();
  }

  function closeLightbox() {
    if (lightbox) lightbox.hidden = true;
  }

  gallery.querySelectorAll(".gallery-open").forEach(function (link) {
    link.addEventListener("click", function (e) {
      e.preventDefault();
      var img = link.querySelector("img");
      openLightbox(link.getAttribute("href"), img ? img.getAttribute("alt") : "");
    });
  });

  thumbs.forEach(function (thumb) {
    thumb.addEventListener("click", function (e) {
      e.preventDefault();
      show(Number(thumb.getAttribute("data-index") || 0));
    });
  });

  var prev = gallery.querySelector(".gallery-prev");
  var next = gallery.querySelector(".gallery-next");
  if (prev) prev.addEventListener("click", function () { show(index - 1); });
  if (next) next.addEventListener("click", function () { show(index + 1); });

  gallery.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight") { show(index + 1); e.preventDefault(); }
    if (e.key === "ArrowLeft") { show(index - 1); e.preventDefault(); }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeLightbox();
    if (lightbox && !lightbox.hidden && e.key === "ArrowRight") show(index + 1);
    if (lightbox && !lightbox.hidden && e.key === "ArrowLeft") show(index - 1);
    if (lightbox && !lightbox.hidden) {
      var img = lightbox.querySelector("img");
      var slideImg = slides[index] && slides[index].querySelector("img");
      if (slideImg) { img.src = slideImg.getAttribute("src"); img.alt = slideImg.getAttribute("alt") || ""; }
    }
  });

  var startX = null;
  gallery.addEventListener("touchstart", function (e) {
    startX = e.changedTouches[0].clientX;
  }, { passive: true });
  gallery.addEventListener("touchend", function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 40) show(index + (dx < 0 ? 1 : -1));
    startX = null;
  }, { passive: true });

  if (slides.length > 1) {
    gallery.setAttribute("tabindex", "0");
    show(0);
  }
})();
