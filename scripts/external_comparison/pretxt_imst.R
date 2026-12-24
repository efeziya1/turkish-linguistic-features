# PreTXT 0.1.0'ın (R paketi, https://github.com/ozguraydin66/PreTXT) UD Turkish-IMST belgelerini nasıl
# tümcelere böldüğünü yazar. imst.py bu dosyayı --values pretxt=<json> ile okur ve sınırları ağaç bankasıyla
# karşılaştırır.
#
# Belgeler imst.py'deki gibi kurulur: train, dev, test dosyalarında her "# newdoc id" bir belge başlatır,
# "# text =" satırları görünmez karakterler (U+00AD, U+200B, U+2060, U+FEFF) silinip özgün sırayla boşlukla
# birleştirilir. PreTXT tümceyi make_wordlist() içinde, boş olmayan satırları boşlukla birleştirip
# textshape::split_sentence() ile böler. Belgeler tek satır olduğu için burada split_sentence() doğrudan kullanılır.
#
# Gerekenler: R, PreTXT ve bağımlılıkları, textshape, jsonlite.
# Veri: Universal Dependencies 2.18, UD_Turkish-IMST (https://github.com/UniversalDependencies/UD_Turkish-IMST).
# Çıktı JSON, karşılaştırma için tümcelerin kendisini içerir (lisans CC BY-NC-SA 4.0): depo dışında tutulur.
#
# Kullanım: Rscript scripts/external_comparison/pretxt_imst.R <UD_Turkish-IMST klasörü> <çıktı.json> [R kitaplık klasörü]
arg <- commandArgs(trailingOnly = TRUE)
if (length(arg) < 2) stop("Kullanım: Rscript pretxt_imst.R <UD_Turkish-IMST klasörü> <çıktı.json> [R kitaplık klasörü]")
if (length(arg) >= 3) .libPaths(c(arg[3], .libPaths()))
for (p in c("PreTXT", "textshape", "jsonlite")) {
  if (!requireNamespace(p, quietly = TRUE)) stop(p, " kurulu değil")
}
gorunmez <- "[\u00ad\u200b\u2060\ufeff]"
kimlik <- character(0)
tumceler <- list()
for (bolum in c("train", "dev", "test")) {
  f <- file.path(arg[1], paste0("tr_imst-ud-", bolum, ".conllu"))
  if (!file.exists(f)) stop(f, " yok. Ağaç bankası: Universal Dependencies 2.18, UD_Turkish-IMST")
  for (satir in readLines(f, encoding = "UTF-8", warn = FALSE)) {
    if (startsWith(satir, "# newdoc id")) {
      kimlik <- c(kimlik, paste0(bolum, ":", trimws(sub("^[^=]*=", "", satir))))
      tumceler[[length(kimlik)]] <- character(0)
    } else if (startsWith(satir, "# text =")) {
      t <- gsub(gorunmez, "", trimws(sub("^[^=]*=", "", satir)), perl = TRUE)
      tumceler[[length(kimlik)]] <- c(tumceler[[length(kimlik)]], t)
    }
  }
}
parca <- lapply(tumceler, function(t) as.character(textshape::split_sentence(paste(t, collapse = " "))[[1]]))
names(parca) <- kimlik
o <- list(version = as.character(packageVersion("PreTXT")), sentences = lapply(parca, I))
writeLines(jsonlite::toJSON(o, auto_unbox = TRUE), arg[2], useBytes = TRUE)
cat("PreTXT", o$version, length(kimlik), "belge,", length(unlist(parca)), "tümce ->", arg[2], "\n")
