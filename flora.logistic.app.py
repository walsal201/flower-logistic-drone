import streamlit as st
import requests
import time
from datetime import datetime

# Configuration
DRONE_API_URL = "https://your-drone-api.com"
NOTIFICATION_API_URL = "https://your-notification-api.com"
ORDER_SYSTEM_URL = "https://your-order-system.com"
SHOP_GPS = {"latitude": 24.7136, "longitude": 46.6753}  # Riyadh example

st.title("🌸 Drone Flower Delivery System")

# Step 1: Receive Order
with st.form("order_form"):
    flower_type = st.selectbox("Flower Type", ["Roses", "Tulips", "Lilies", "Orchids"])
    quantity = st.number_input("Quantity", min_value=1, step=1)
    customer_email = st.text_input("Customer Email")
    customer_phone = st.text_input("Customer Phone")
    customer_lat = st.number_input("Customer Latitude", format="%.6f")
    customer_lon = st.number_input("Customer Longitude", format="%.6f")
    submitted = st.form_submit_button("Submit Order")

if submitted:
    order_id = f"ORD-{int(time.time())}"
    st.success(f"Order ID: {order_id}")

    # Step 2: Assign Drone
    assign_payload = {
        "orderId": order_id,
        "flowerType": flower_type,
        "quantity": quantity
    }
    assign_response = requests.post(f"{DRONE_API_URL}/assign", json=assign_payload)
    drone_id = assign_response.json().get("droneId")
    st.write(f"🚁 Assigned Drone ID: {drone_id}")

    # Step 3: Send Pickup Command
    pickup_payload = {
        "droneId": drone_id,
        "orderId": order_id,
        "pickupLocation": SHOP_GPS
    }
    requests.post(f"{DRONE_API_URL}/pickup", json=pickup_payload)
    st.write("📦 Pickup command sent to drone.")

    # Step 4: Simulate Pickup Confirmation
    with st.spinner("Waiting for pickup confirmation..."):
        time.sleep(5)
    st.success("✅ Flowers picked up by drone.")

    # Step 5: Send Delivery Command
    delivery_payload = {
        "droneId": drone_id,
        "orderId": order_id,
        "deliveryLocation": {
            "latitude": customer_lat,
            "longitude": customer_lon
        }
    }
    requests.post(f"{DRONE_API_URL}/deliver", json=delivery_payload)
    st.write("🚚 Delivery command sent to drone.")

    # Step 6: Track Drone
    track_response = requests.get(
        f"{DRONE_API_URL}/track/{drone_id}",
        params={"orderId": order_id}
    )
    gps_coordinates = track_response.json().get("coordinates")
    st.map([gps_coordinates] if gps_coordinates else [])

    # Step 7: Simulate Delivery Confirmation
    with st.spinner("Waiting for delivery confirmation..."):
        time.sleep(5)
    st.success("🎉 Delivery confirmed!")

    # Step 8: Notify Customer
    notify_payload = {
        "customerEmail": customer_email,
        "customerPhone": customer_phone,
        "orderId": order_id,
        "message": "Your flower delivery has been successfully completed! Thank you for your order.",
        "deliveryTime": datetime.utcnow().isoformat()
    }
    requests.post(NOTIFICATION_API_URL, json=notify_payload)
    st.write("📨 Customer notified.")

    # Step 9: Update Order Status
    update_payload = {
        "status": "delivered",
        "deliveredAt": datetime.utcnow().isoformat(),
        "droneId": drone_id,
        "gpsCoordinates": gps_coordinates
    }
    requests.put(f"{ORDER_SYSTEM_URL}/orders/{order_id}", json=update_payload)
    st.write("📋 Order status updated.")

    # Step 10: Return Confirmation
    st.success("🌸 Order completed and logged successfully.")
