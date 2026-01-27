import { FullSlug } from "../../util/path"

declare const fetchData: Promise<any>

async function updateTitle(currentSlug: FullSlug) {
  const data = await fetchData
  const entry = data[currentSlug]
  
  const titleEl = document.querySelector(".article-title")
  if (titleEl && entry && entry.titleZh) {
       // Avoid duplicates
       if (titleEl.querySelector(".lang-zh")) return

       const enTitle = titleEl.textContent
       titleEl.classList.add("dual-lang")
       titleEl.innerHTML = `<span class="lang-en">${enTitle}</span><span class="lang-zh">${entry.titleZh}</span>`
  }
}


document.addEventListener("nav", async (e: CustomEventMap["nav"]) => {
  const currentSlug = e.detail.url
  await updateTitle(currentSlug)
})

// Initial load check
// Initial load check
const currentUrl = window.location.pathname
const cleanSlug = decodeURI(currentUrl).replace(/^\//, "") as FullSlug
updateTitle(cleanSlug)
