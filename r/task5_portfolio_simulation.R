# Portfolio Theory Task 5 -- transparent base-R educational reimplementation.
# Usage: Rscript r/task5_portfolio_simulation.R data/synthetic_daily_prices.csv outputs
# Requires columns Date,Ticker,Close; six equities as in the university group case.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1L) stop("Supply a local long-format daily price CSV")
input <- args[[1L]]
outdir <- if (length(args) >= 2L) args[[2L]] else "outputs"
raw <- read.csv(input, stringsAsFactors=FALSE)
stopifnot(all(c("Date","Ticker","Close") %in% names(raw)))
raw$Date <- as.Date(raw$Date)
raw$Close <- as.numeric(raw$Close)
stopifnot(!anyNA(raw[,c("Date","Ticker","Close")]), all(raw$Close>0))
stopifnot(!anyDuplicated(raw[,c("Date","Ticker")]))
raw <- raw[order(raw$Date,raw$Ticker), ]
wide <- reshape(raw, idvar="Date",timevar="Ticker",direction="wide")
wide <- wide[order(wide$Date), ]
cols <- grep("^Close\\.",names(wide),value=TRUE)
stopifnot(length(cols) >= 2L)
prices <- as.matrix(wide[,cols,drop=FALSE]); storage.mode(prices) <- "double"
keep <- complete.cases(prices)
prices <- prices[keep,,drop=FALSE]
stopifnot(nrow(prices)>=10L)
ret <- prices[-1,,drop=FALSE]/prices[-nrow(prices),,drop=FALSE]-1
stopifnot(all(is.finite(ret)))
mu_a <- colMeans(ret)*252
sigma_a <- cov(ret)*252
set.seed(2026)
n <- 5000L
weights <- matrix(rexp(n*ncol(ret)),nrow=n,ncol=ncol(ret))
weights <- weights/rowSums(weights)
portfolio_return <- as.vector(weights %*% mu_a)
portfolio_risk <- sqrt(rowSums((weights %*% sigma_a)*weights))
rf <- 0
portfolio_sharpe <- ifelse(portfolio_risk>0,(portfolio_return-rf)/portfolio_risk,NA_real_)
stopifnot(all(is.finite(portfolio_risk)),any(is.finite(portfolio_sharpe)))
min_idx <- which.min(portfolio_risk)
max_idx <- which.max(portfolio_sharpe)
colnames(weights) <- sub("^Close\\.","",cols)
result <- data.frame(portfolio_id=seq_len(n),weights,annual_expected_return=portfolio_return,
                     annual_volatility=portfolio_risk,sharpe=portfolio_sharpe,check.names=FALSE)
dir.create(outdir,showWarnings=FALSE,recursive=TRUE)
write.csv(result,file.path(outdir,"simulated_portfolios.csv"),row.names=FALSE)
write.csv(result[c(min_idx,max_idx), ],file.path(outdir,"selected_portfolios.csv"),row.names=FALSE)
png(file.path(outdir,"portfolio_risk_return.png"),width=1100,height=750)
plot(portfolio_risk,portfolio_return,pch=16,cex=.45,col=rgb(.2,.4,.7,.25),
     xlab="Annualized volatility",ylab="Arithmetic annual expected return",
     main="Long-only Monte Carlo portfolios (5,000 synthetic candidates)")
points(portfolio_risk[min_idx],portfolio_return[min_idx],pch=19,cex=1.5,col="darkgreen")
points(portfolio_risk[max_idx],portfolio_return[max_idx],pch=19,cex=1.5,col="firebrick")
legend("topleft",legend=c("Minimum sampled risk","Highest sampled Sharpe"),
       col=c("darkgreen","firebrick"),pch=19)
dev.off()
cat("Minimum sampled risk:",portfolio_risk[min_idx],"\n")
cat("Maximum sampled Sharpe:",portfolio_sharpe[max_idx],"\n")
cat("These are sampled candidates, not an analytically optimized efficient frontier.\n")
