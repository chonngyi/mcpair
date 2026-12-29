// Enhance the static four-row comparison. The archived CSV is the source for ratios.js.
(() => {
  if (typeof ratios === "undefined") return
  const filters = document.getElementById("filters")
  const fields = Array.from(filters.querySelectorAll("select"))
  const share = document.getElementById("share")
  const reference = document.getElementById("reference")
  const plot = document.getElementById("explorer")
  const language = document.querySelector("nav [hreflang]")
  const units = document.documentElement.lang === "zh" ? " MeV/核子" : " MeV/nucleon"
  const samples = plot.querySelectorAll(".sample:not(.labels):not([aria-hidden])")
  const ticks = plot.querySelectorAll(".ticks span")
  const csv = samples[0].querySelector("a").href.split("#")[0]
  const initial = "4pi/middle/n"

  function render(selection) {
    const key = selection.replaceAll("/", "|")
    const data = ratios[key]
    const labels = fields.map((field, i) => {
      field.value = selection.split("/")[i]
      return field.selectedOptions[0].text
    })
    plot.querySelector("h2").textContent = labels[0] + " · " + labels[1] + units + " · " + labels[2]
    // Five evenly spaced ticks with half a step of padding at each end.
    const low = Math.min(...data.map(row => row[3]))
    const high = Math.max(...data.map(row => row[4]))
    const step = [0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5].find(s =>
      (Math.floor(low / s + 0.5) + 4.5) * s >= high)
    const start = (Math.floor(low / step + 0.5) - 0.5) * step
    ticks.forEach((tick, i) => {
      tick.textContent = (start + (i + 0.5) * step).toFixed(step < 0.1 || step === 0.25 ? 2 : 1)
    })
    samples.forEach((sample, i) => {
      const [line, value, se, lower, upper] = data[i]
      const bar = sample.querySelector("i")
      bar.style.left = (lower - start) * 20 / step + "%"
      bar.style.width = (upper - lower) * 20 / step + "%"
      const link = sample.querySelector("a")
      link.href = csv + "#L" + line
      link.firstChild.textContent = value.toFixed(3)
      link.querySelector(".unc").textContent = " ± " + (2 * se).toFixed(3)
    })
    const source = data.map(([line], i) => {
      const g = i < 2 ? "g4-default" : "g4-cluster-off"
      const f = i % 2 ? "fluka-coalesce" : "fluka-default"
      return "L" + line + "  " + g + " / " + f
    })
    reference.querySelector("pre").textContent = [
      "four-cells.csv", "region / band / metric", selection.split("/").join(" / "), "", ...source
    ].join("\n")
    share.hash = selection
    language.hash = selection
  }

  function restore() {
    const selection = location.hash.slice(1)
    if (selection && document.getElementById(selection)) return
    render(Object.hasOwn(ratios, selection.split("/").join("|")) && selection.split("/").length === 3
      ? selection : initial)
  }

  filters.addEventListener("change", () => {
    const selection = fields.map(field => field.value).join("/")
    history.replaceState(null, "", "#" + selection)
    render(selection)
  })
  window.addEventListener("hashchange", restore)
  render(initial)
  restore()
  share.hidden = reference.hidden = filters.hidden = false
})()
