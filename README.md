# Bookstore Robot - Servis Robotu / Çoklu Görev QR Doğrulama

ROS1 Noetic + TurtleBot3 tabanlı servis robotu ödevi. Robot, kitabevi ortamında 4 görev noktasına navigate ederek QR kod doğrulaması yapar.

## Gereksinimler

- Ubuntu 20.04
- ROS Noetic
- TurtleBot3 paketleri
- AWS RoboMaker Bookstore World

```bash
sudo apt install ros-noetic-turtlebot3 ros-noetic-turtlebot3-simulations
sudo apt install ros-noetic-navigation ros-noetic-gmapping
pip3 install qrcode[pil] pyzbar
sudo apt install libzbar0
```

## Kurulum

```bash
cd ~/catkin_ws/src
git clone https://github.com/aws-robotics/aws-robomaker-bookstore-world.git
cd ~/catkin_ws
catkin_make
source devel/setup.bash
echo "export TURTLEBOT3_MODEL=waffle_pi" >> ~/.bashrc
source ~/.bashrc
```

## Çalıştırma

### 1. Simülasyon
```bash
roslaunch bookstore_robot simulation.launch
```

### 2. Navigation (yeni terminal)
```bash
roslaunch bookstore_robot navigation.launch
```

### 3. Task Manager (yeni terminal)
```bash
roslaunch bookstore_robot task_manager.launch
```

### SLAM ile Harita Çıkarma (opsiyonel)
```bash
roslaunch bookstore_robot simulation.launch
roslaunch bookstore_robot slam.launch
roslaunch turtlebot3_teleop turtlebot3_teleop_key.launch
# Gezindikten sonra:
rosrun map_server map_saver -f ~/catkin_ws/src/bookstore_robot/maps/map
```

## Topic / Service / Action Yapıları

| Tür | İsim | Açıklama |
|-----|------|----------|
| Topic (sub) | `/qr_result` | QR okuma sonucu |
| Topic (pub) | `/qr_result` | QR simülasyon yayını |
| Topic (sub) | `/camera/rgb/image_raw` | Kamera görüntüsü |
| Topic (sub) | `/odom` | Robot odometrisi |
| Topic (sub) | `/scan` | Lidar verisi |
| Action | `/move_base` | Navigasyon hedefi |
| Topic (sub) | `/amcl_pose` | AMCL lokalizasyon |

## Görev Noktaları

| Nokta | X | Y |
|-------|---|---|
| INFORMATION_DESK | 5.24 | -1.74 |
| SCIENCE_SECTION | 0.10 | -3.00 |
| NOVEL_SECTION | -5.48 | -2.80 |
| CHECKOUT_AREA | -2.04 | 5.01 |

## Repo Yapısı
bookstore_robot/
├── launch/
│   ├── simulation.launch
│   ├── slam.launch
│   ├── navigation.launch
│   └── task_manager.launch
├── src/
│   ├── task_manager.py
│   └── qr_reader.py
├── config/
│   └── mission.yaml
├── maps/
│   ├── map.yaml
│   └── map.pgm
└── models/
├── qr_information_desk/
├── qr_science_section/
├── qr_novel_section/
└── qr_checkout_area/
