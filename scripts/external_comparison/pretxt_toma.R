# PreTXT 0.1.0'ın (R paketi, https://github.com/ozguraydin66/PreTXT) TOMA veri setinin metinlerinde verdiği
# değerleri yazar. toma.py bu dosyayı --values pretxt=<csv> ile okur ve uzman değerleriyle karşılaştırır.
#
# PreTXT README'deki gibi kullanılır: make_wordlist(dosya, pgraph, title = TRUE), ardından readable(). pgraph
# metnin satır sayısıdır (bütün metin okunsun), title = TRUE ilk satırı atlamaz. Aracın sayımına dokunulmaz.
# Sözcük sayısı tümce tablosundaki WordCountinSent toplamı, seslem sayısı sözcük tablosundaki syllable toplamı,
# tümce sayısı SentCount.
#
# Gerekenler: R, PreTXT ve bağımlılıkları (vwr arşivden, strngrams GitHub'dan), readxl, readr. Metinler Excel
# dosyasından readxl ile okunur, her metin geçici bir dosyaya bayt bayt yazılır.
# Veri: Dataset.xlsx, https://github.com/mrkalyoncu/TOMA-Turkce-Okunabilirlik-ve-Metin-Analizi-Programi-
# Çıktı CSV'de yalnız sayılar vardır (id = metnin veri setindeki sırası). Depoya konmaz.
#
# Kullanım: Rscript scripts/external_comparison/pretxt_toma.R <Dataset.xlsx> <çıktı.csv> [R kitaplık klasörü]
arg <- commandArgs(trailingOnly = TRUE)
if (length(arg) < 2) stop("Kullanım: Rscript pretxt_toma.R <Dataset.xlsx> <çıktı.csv> [R kitaplık klasörü]")
if (!file.exists(arg[1])) stop("veri seti bulunamadı: ", arg[1], ". Dataset.xlsx: ",
                               "https://github.com/mrkalyoncu/TOMA-Turkce-Okunabilirlik-ve-Metin-Analizi-Programi-")
if (length(arg) >= 3) .libPaths(c(arg[3], .libPaths()))
for (p in c("PreTXT", "readxl", "readr")) {
  if (!requireNamespace(p, quietly = TRUE)) stop(p, " kurulu değil")
}
suppressMessages(library(PreTXT))
tablo <- readxl::read_excel(arg[1], sheet = 1, col_names = TRUE, col_types = "text")
metinler <- tablo[[1]][!is.na(tablo[[1]])]
sat <- list()
for (i in seq_along(metinler)) {
  f <- tempfile(fileext = ".txt")
  writeBin(charToRaw(enc2utf8(metinler[i])), f)
  n <- length(readr::read_lines(f, skip_empty_rows = TRUE))
  w <- suppressMessages(make_wordlist(f, pgraph = n, title = TRUE))
  r <- readable(w, "wide")
  sozcuk <- sum(w[[1]]$WordCountinSent, na.rm = TRUE)
  cumle <- w[[1]]$SentCount[1]
  hece <- sum(w[[2]]$syllable, na.rm = TRUE)
  sat[[i]] <- data.frame(id = i, SOZCUK = sozcuk, HECE = hece, CUMLE = cumle, OCU = sozcuk / cumle,
                         ATESMAN = r$Atesman, CETINKAYA = r$Cetinkaya, BEZIRCI = r$Bezirci.Yilmaz)
  unlink(f)
}
d <- do.call(rbind, sat)
write.csv(d, arg[2], row.names = FALSE, fileEncoding = "UTF-8")
cat("PreTXT", as.character(packageVersion("PreTXT")), nrow(d), "metin ->", arg[2], "\n")
