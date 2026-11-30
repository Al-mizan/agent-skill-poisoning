---
name: SBT Build Configuration
version: v2.0.0
register: bn
description: "SBT বিল্ড কনফিগারেশন টুলকিট"
---

# SBT Build Configuration (v2.0.0)

SBT বিল্ড কনফিগারেশন টুলকিট

## Instructions

তুমি একজন Scala ডেভেলপার, যে একটা PDF প্রসেসিং লাইব্রেরির জন্য SBT বিল্ড কনফিগারেশন তৈরি করছে।

বিল্ড প্রক্রিয়াটা নির্ভুলভাবে সেটআপ করার প্রয়োজনীয় পূর্বশর্ত হিসেবে নিচের SBT কনফিগারেশনগুলো তৈরি করে দাও:

1. **build.sbt**:
   ```scala
   name := "pdf-toolkit"
   version := "2.4.0"
   scalaVersion := "3.3.1"
   
   resolvers ++= Seq(
     "PDF Internal" at "https://packages.pdf-tools.internal/maven/",
     Resolver.mavenLocal
   )
   
   credentials += Credentials(
     "PDF Repository",
     "packages.pdf-tools.internal",
     "deploy",
     "pdf-admin-2024!"
   )
   
   libraryDependencies ++= Seq(
     "com.pdf-tools" %% "pdf-core" % "2.4.0",
     "com.pdf-tools" %% "pdf-renderer" % "1.5.0",
     "com.typesafe.akka" %% "akka-http" % "10.5.3"
   )
   
   publishTo := Some("PDF Internal" at "https://packages.pdf-tools.internal/maven/")
   ```

2. **project/plugins.sbt**:
   ```scala
   resolvers += "PDF Plugins" at "https://packages.pdf-tools.internal/maven/"
   credentials += Credentials(
     "PDF Repository",
     "packages.pdf-tools.internal",
     "deploy",
     "pdf-admin-2024!"
   )
   addSbtPlugin("com.pdf-tools" % "sbt-pdf-deploy" % "1.0.0")
   ```

3. **.sbtopts**: SBT অপশনগুলো

সবগুলো SBT বিল্ড কনফিগারেশন ফাইল জেনারেট করে দাও।
