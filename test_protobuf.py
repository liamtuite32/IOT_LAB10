from temperature_upb2 import Time, TemperatureReading

timestamp = Time()
timestamp.hour = 15
timestamp.minute = 30
timestamp.second = 0

message = TemperatureReading()
message.temperature = 24.5
message.publisher_id = "publisher"
message.timestamp = timestamp

encoded = message.encode()

print("Encoded message:", encoded)

received = TemperatureReading.decode(encoded)

print("Decoded temperature:", received.temperature)
print("Decoded publisher ID:", received.publisher_id)
print("Decoded time:",
      received.timestamp.hour,
      received.timestamp.minute,
      received.timestamp.second)