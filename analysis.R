data <- read.csv("data/cleaned_students.csv")
head(data)
summary(data)
mean(data$marks)
median(data$marks)
aggregate(marks ~ subject, data, mean)
table(data$result)
hist(
  data$marks,
  main = "Student Marks Distribution",
  xlab = "Marks",
  col = "skyblue"
)
subject_avg <- aggregate(marks ~ subject, data, mean)
barplot(
  subject_avg$marks,
  names.arg = subject_avg$subject,
  main = "Average Marks by Subject",
  col = "lightblue"
)
plot(
  data$attendance,
  data$marks,
  main = "Attendance vs Marks",
  xlab = "Attendance",
  ylab = "Marks"
)