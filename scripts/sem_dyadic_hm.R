# Propuesta metodologica 2026-12-05; no importar datos personales a Git/Notion.
# source() define funciones y sintaxis: no instala paquetes, estima ni exporta datos.
# Dependencias de estimacion: lavaan, semTools; lectura de versiones: jsonlite.
# Ver docs/06_modelos_y_variable_objetivo/SEM_DYADIC_HM.md. Las claves solo valen para las copias confirmadas.

item_names <- function(prefix, numbers, role) {
  sprintf("%s_%02d_%s", prefix, numbers, role)
}
anx_items <- c(2, 3, 7, 8, 10, 12)
avo_items <- c(1, 4, 5, 6, 9, 11)
roles <- c("H", "M")
factor_items <- list()
for (r in roles) {
  factor_items[[paste0("ANX_", r)]] <- item_names("ecr12", anx_items, r)
  factor_items[[paste0("AVO_", r)]] <- item_names("ecr12", avo_items, r)
  factor_items[[paste0("RAS7_", r)]] <- item_names("ras7", 1:7, r)
}
ordered_items <- unname(unlist(factor_items))
measurement_syntax <- paste(vapply(names(factor_items), function(f) {
  paste(f, "=~", paste(factor_items[[f]], collapse = " + "))
}, character(1)), collapse = "\n")
homologous_errors <- paste(c(
  sprintf("ecr12_%02d_H ~~ ecr12_%02d_M", 1:12, 1:12),
  sprintf("ras7_%02d_H ~~ ras7_%02d_M", 1:7, 1:7)
), collapse = "\n")
measurement_syntax <- paste(measurement_syntax, homologous_errors, sep = "\n")
# cfa() estima las 15 covarianzas entre los 6 factores por defecto.
cfa_syntax <- measurement_syntax

apim_paths <- '
RAS7_H ~ aAH*ANX_H + pAH*ANX_M + aVH*AVO_H + pVH*AVO_M
RAS7_M ~ aAM*ANX_M + pAM*ANX_H + aVM*AVO_M + pVM*AVO_H
RAS7_H ~~ RAS7_M
ANX_H ~~ AVO_H + ANX_M + AVO_M
AVO_H ~~ ANX_M + AVO_M
ANX_M ~~ AVO_M
delta_actor_anx := aAH - aAM
delta_partner_anx := pAH - pAM
delta_actor_avo := aVH - aVM
delta_partner_avo := pVH - pVM
'
apim_syntax <- paste(measurement_syntax, apim_paths, sep = "\n")
role_constraints <- '
aAH == aAM
pAH == pAM
aVH == aVM
pVH == pVM
'

# Cierre documental explicito, NO deducido del rango observado ni de un nombre.
scoring_config <- list(
  instruments_confirmed = FALSE,
  expected_versions = c(tipi_version = NA_character_,
                        ecr12_version = NA_character_,
                        ras7_version = NA_character_),
  ras_min = 1L, ras_max = NA_integer_, ras_reverse = c(4L, 7L),
  ecr_reverse = 11L, tipi_reverse = c(2L, 4L, 6L, 8L, 10L)
)

need_package <- function(p) {
  if (!requireNamespace(p, quietly = TRUE)) {
    stop("Falta el paquete ", p, ". Instalarlo en una biblioteca R autorizada.")
  }
}
check_versions <- function(raw, cfg) {
  need_package("jsonlite")
  for (field in names(cfg$expected_versions)) {
    if (!field %in% names(raw)) stop("Falta ", field)
    for (i in seq_len(nrow(raw))) {
      z <- tryCatch(jsonlite::fromJSON(raw[[field]][i]), error = function(e) NULL)
      if (!is.list(z) || !all(roles %in% names(z))) {
        stop("Version individual H/M no verificable en ", field, ", fila ", i)
      }
      if (any(vapply(z[roles], function(v) {
        !is.character(v) || length(v) != 1L || is.na(v) ||
          v != cfg$expected_versions[[field]]
      }, logical(1)))) stop("Copia incompatible en ", field, ", fila ", i)
    }
  }
}
strict_mean <- function(d, cols) rowMeans(d[, cols, drop = FALSE], na.rm = FALSE)

prepare_sem <- function(raw, cfg = scoring_config, eligibility_confirmed = FALSE) {
  if (!nrow(raw)) stop("El CSV solo tiene encabezados; no hay observaciones.")
  if (!isTRUE(eligibility_confirmed)) {
    stop("Aplicar antes inclusion bilateral, consentimiento, ventana T0/T1 y validacion de episodios.")
  }
  if (!isTRUE(cfg$instruments_confirmed) ||
      anyNA(cfg$expected_versions) || any(!nzchar(cfg$expected_versions)) ||
      is.na(cfg$ras_max) || !cfg$ras_max %in% c(5L, 7L)) {
    stop("Cerrar copia/orden/rango/inversiones de instrumentos y completar scoring_config.")
  }
  keys <- c("relationship_id", "person_id_H", "person_id_M")
  stopifnot(all(keys %in% names(raw)))
  if (anyNA(raw[keys]) || any(vapply(raw[keys], function(v) any(!nzchar(trimws(v))), logical(1))) ||
      anyDuplicated(raw$relationship_id) || any(raw$person_id_H == raw$person_id_M)) {
    stop("Identificadores ausentes, duplicados o miembros identicos.")
  }
  pair_key <- apply(raw[c("person_id_H", "person_id_M")], 1, function(v) paste(sort(v), collapse = "|"))
  if (anyDuplicated(pair_key)) stop("Par repetido: resolver episodio antes del SEM.")
  if (anyDuplicated(c(raw$person_id_H, raw$person_id_M))) {
    stop("Personas repetidas entre relaciones: adaptar inferencia por componentes antes del SEM estandar.")
  }
  check_versions(raw, cfg)
  d <- raw  # los originales NO se modifican; d contiene las copias orientadas
  for (r in roles) {
    for (spec in list(list("tipi", 1:10, 1, 7, cfg$tipi_reverse),
                      list("ecr12", 1:12, 1, 7, cfg$ecr_reverse),
                      list("ras7", 1:7, cfg$ras_min, cfg$ras_max, cfg$ras_reverse))) {
      cols <- item_names(spec[[1]], spec[[2]], r)
      if (!all(cols %in% names(d))) stop("Faltan items de ", spec[[1]])
      for (nm in cols) {
        original <- d[[nm]]
        v <- suppressWarnings(as.numeric(as.character(original)))
        if (any(!is.na(original) & is.na(v))) stop("Valor no numerico en ", nm)
        if (any(!is.na(v) & (!is.finite(v) | v < spec[[3]] | v > spec[[4]] | v != floor(v)))) {
          stop("Respuesta fuera de rango o no entera en ", nm)
        }
        d[[nm]] <- v
      }
      rev <- item_names(spec[[1]], spec[[5]], r)
      d[rev] <- lapply(d[rev], function(v) spec[[3]] + spec[[4]] - v)
    }
    pairs <- list(e = c(1, 6), a = c(2, 7), c = c(3, 8), o = c(5, 10))
    for (f in names(pairs)) d[[paste0("big_five_", f, "_", r)]] <-
      strict_mean(d, item_names("tipi", pairs[[f]], r))
    # Tras invertir TIPI 4: media(4R,9) = ESTABILIDAD; n = 8 - estabilidad.
    d[[paste0("big_five_n_", r)]] <- 8 - strict_mean(d, item_names("tipi", c(4, 9), r))
    d[[paste0("apego_ansiedad_", r)]] <- strict_mean(d, item_names("ecr12", anx_items, r))
    d[[paste0("apego_evitacion_", r)]] <- strict_mean(d, item_names("ecr12", avo_items, r))
    d[[paste0("satisfaccion_ras_", r)]] <- strict_mean(d, item_names("ras7", 1:7, r))
  }
  # Regla conservadora del prototipo: no prorratear compuestos incompletos.
  # El AFC/SEM conserva items observados para el tratamiento de faltantes elegido.
  d
}

# DRSA de valor_familia como ejemplo. Una media COMUN, nunca una por rol.
# En evaluacion predictiva: estimar center solo en train y reutilizar en test.
add_drsa <- function(d, base = "valor_familia", center = NULL) {
  cols <- paste0(base, "_", roles)
  stopifnot(all(cols %in% names(d)), all(vapply(d[cols], is.numeric, logical(1))))
  if (is.null(center)) center <- mean(unlist(d[cols]), na.rm = TRUE)
  if (length(center) != 1L || !is.finite(center)) stop("Centro global no estimable.")
  d$xH <- d[[cols[1]]] - center
  d$xM <- d[[cols[2]]] - center
  d$xH2 <- d$xH^2; d$xHxM <- d$xH * d$xM; d$xM2 <- d$xM^2
  list(data = d, center = center)
}
drsa_paths <- '
RAS7_H ~ b1H*xH + b2H*xM + b3H*xH2 + b4H*xHxM + b5H*xM2
RAS7_M ~ b1M*xM + b2M*xH + b3M*xM2 + b4M*xHxM + b5M*xH2
RAS7_H ~~ RAS7_M
a1H := b1H + b2H
a2H := b3H + b4H + b5H
a3H := b1H - b2H
a4H := b3H - b4H + b5H
a1M := b1M + b2M
a2M := b3M + b4M + b5M
a3M := b1M - b2M
a4M := b3M - b4M + b5M
'
# Modelo DRSA separado con medida RAS, o extension de APIM con covarianzas
# explicitas de x y apego (no mezclarlos con fixed.x sin revisar supuestos).
ras_measurement <- paste(
  paste(vapply(paste0("RAS7_", roles), function(f) paste(f, "=~", paste(factor_items[[f]], collapse = " + ")), character(1)), collapse = "\n"),
  paste(sprintf("ras7_%02d_H ~~ ras7_%02d_M", 1:7, 1:7), collapse = "\n"), sep = "\n")
drsa_syntax <- paste(ras_measurement, drsa_paths, sep = "\n")

# Transferencia de la especificacion de medida aprobada, SIN congelar estimates.
# Se quitan solo covarianzas RAS-predictores: se sustituyen por regresiones.
as_structural_measurement <- function(syntax) {
  endo <- c("RAS7_H", "RAS7_M")
  exo <- c("ANX_H", "ANX_M", "AVO_H", "AVO_M")
  lines <- strsplit(as.character(syntax), "\n")[[1]]
  drop <- vapply(lines, function(line) {
    if (!grepl("~~", line, fixed = TRUE)) return(FALSE)
    sides <- strsplit(line, "~~", fixed = TRUE)[[1]]
    lhs <- trimws(sides[1])
    rhs <- unique(regmatches(sides[2], gregexpr("[A-Za-z][A-Za-z0-9_]*", sides[2]))[[1]])
    other <- intersect(rhs, c(endo, exo))
    cross <- (lhs %in% endo && any(other %in% exo)) ||
      (lhs %in% exo && any(other %in% endo))
    if (cross && length(other) != 1L) stop("Desglosar covarianzas factoriales: una pareja por linea.")
    cross
  }, logical(1))
  # Mantener labels y restricciones EXACTAS, sin renumerar referencias .p de lavaan.
  regressions <- paste(strsplit(apim_paths, "\n")[[1]][
    grepl("~[^~]|:=", strsplit(apim_paths, "\n")[[1]]) &
      !grepl("~~", strsplit(apim_paths, "\n")[[1]])], collapse = "\n")
  paste(paste(lines[!drop], collapse="\n"), regressions,
        "RAS7_H ~~ RAS7_M", sep="\n")
}

fit_cfa <- function(d, estimator = c("WLSMV", "MLR"), syntax = cfa_syntax) {
  need_package("lavaan"); estimator <- match.arg(estimator)
  if (estimator == "WLSMV") {
    lavaan::cfa(syntax, data = d, ordered = ordered_items, estimator = "WLSMV",
                parameterization = "theta", missing = "pairwise", meanstructure = TRUE)
  } else {
    lavaan::cfa(syntax, data = d, estimator = "MLR", missing = "fiml", meanstructure = TRUE)
  }
}

# longFacNames reutiliza el generador de igualdad dentro de una fila diadica.
# H/M NO se pasan como grupos independientes ni se interpretan como tiempos.
invariance_syntax <- function(d, equal = character(), ordinal = TRUE) {
  need_package("semTools")
  long <- list(ANX = c("ANX_H", "ANX_M"), AVO = c("AVO_H", "AVO_M"),
               RAS7 = c("RAS7_H", "RAS7_M"))
  args <- list(configural.model = cfa_syntax, data = d,
               parameterization = "theta", ID.fac = "std.lv",
               longFacNames = long, long.equal = equal, auto = "all",
               meanstructure = TRUE)
  if (ordinal) {
    args$ordered <- ordered_items; args$ID.cat <- "Wu.Estabrook.2016"
  }
  as.character(do.call(semTools::measEq.syntax, args))
}

fit_apim <- function(d, accepted_measurement_syntax, estimator = c("WLSMV", "MLR")) {
  need_package("lavaan"); estimator <- match.arg(estimator)
  model <- as_structural_measurement(accepted_measurement_syntax)
  args <- list(model = model, data = d, estimator = estimator,
               meanstructure = TRUE, parameterization = "theta")
  if (estimator == "WLSMV") {
    args$ordered <- ordered_items; args$missing <- "pairwise"
  } else args$missing <- "fiml"
  do.call(lavaan::sem, args)
}

# Ejemplo de ejecucion DESPUES de cerrar protocolo/copias y disponer de datos:
# raw <- read.csv("RUTA_PRIVADA.csv", check.names=FALSE, na.strings=c("", "NA"))
# cfg <- scoring_config  # completar expected_versions y ras_max desde copias reales
# cfg$instruments_confirmed <- TRUE
# d <- prepare_sem(raw, cfg, eligibility_confirmed=TRUE)
# s0 <- invariance_syntax(d)
# sT <- invariance_syntax(d, "thresholds")
# sL <- invariance_syntax(d, c("thresholds", "loadings"))
# sI <- invariance_syntax(d, c("thresholds", "loadings", "intercepts"))
# f0 <- fit_cfa(d, "WLSMV", s0); fT <- fit_cfa(d, "WLSMV", sT)
# fL <- fit_cfa(d, "WLSMV", sL); fI <- fit_cfa(d, "WLSMV", sI)
# lavaan::lavTestLRT(f0, fT, fL, fI)  # diferencia robusta, misma muestra/estimador
# Revisar admisibilidad, categorias, residuos, ajuste e invarianza parcial si procede.
# fSEM <- fit_apim(d, accepted_measurement_syntax=sL, estimator="WLSMV")
# lavaan::lavTestWald(fSEM, constraints=role_constraints)
# lavaan::lavTestWald(fSEM, constraints="aAH == aAM")
# Para comparar un modelo restringido: actualizarlo con las mismas restricciones
# de medida y usar lavTestLRT(); nunca restar los chi-cuadrados robustos a mano.
# summary(fSEM, fit.measures=TRUE, standardized=TRUE, rsquare=TRUE)
# sessionInfo()  # guardar versiones de paquetes, semilla y configuracion, sin datos
