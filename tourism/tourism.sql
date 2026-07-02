-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: May 18, 2025 at 02:30 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `tourism`
--

-- --------------------------------------------------------

--
-- Table structure for table `destinations`
--

CREATE TABLE `destinations` (
  `id` int(11) NOT NULL,
  `name` varchar(255) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `latitude` decimal(9,6) DEFAULT NULL,
  `longitude` decimal(9,6) DEFAULT NULL,
  `tags` text DEFAULT NULL,
  `image` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `destinations`
--

INSERT INTO `destinations` (`id`, `name`, `description`, `latitude`, `longitude`, `tags`, `image`) VALUES
(1, 'Mt. Matutum Phase 1 Camp', 'A scenic stratovolcano standing at 2,286 meters, offering challenging hiking trails through lush forests and rewarding summit views. Popular for camping and birdwatching with diverse flora and fauna.', 6.355388, 125.069056, 'hiking,camping', '/static/images/mt_matutum.jpg'),
(2, 'Tarsier Sanctuary', 'A conservation area protecting the endangered Philippine tarsiers, where visitors can observe these tiny primates in their natural habitat through guided educational tours.', 6.350000, 124.970000, 'wildlife,education', '/static/images/tarsier.jpg'),
(3, 'SG FARM', 'An agritourism destination featuring organic farming activities, farm-to-table experiences, and nature trails through agricultural landscapes with mountain views.', 6.339237, 125.037098, 'hiking,wildlife', '/static/images/SG_FARM.jpg'),
(4, 'CAMP 1103', 'An adventure basecamp offering outdoor activities like trekking, zip-lining, and overnight camping amidst pine tree landscapes and cool mountain air.', 6.352332, 125.042670, 'hiking,camping', '/static/images/CAMP 1103.jpg'),
(5, 'Britannika Golf Course Inc.', 'A premier 18-hole golf resort with luxury accommodations, professional coaching facilities, and scenic fairways set against Mindanao\'s mountainous backdrop.', 6.380915, 124.981565, 'sports,hotel,education,resort', '/static/images/Britannika Golf Course Inc..jpg'),
(6, 'Euphoria Flower Farm Adventure Park', 'A colorful hillside destination featuring vast flower fields, Instagram-worthy landscapes, and outdoor activities like hiking and glamping amidst blooming gardens.', 6.341205, 125.027236, 'hiking,camping,park', '/static/images/Euphoria Flower Farm Adventure Park.jpg'),
(7, 'TANIONGON SPRING RESORT', 'A natural spring resort with crystal-clear pools, picnic areas, and rustic cottages nestled in a forested valley near Mt. Matutum\'s foothills.', 6.392143, 124.984120, 'wildlife,hotel,resort', '/static/images/TANIONGON SPRING RESORT.jpg'),
(8, 'MAGSANGYAW LAND OF PRAISE', 'A spiritual retreat and eco-park with prayer gardens, hiking paths to panoramic viewpoints, and camping areas surrounded by diverse wildlife.', 6.394760, 125.035448, 'hiking,camping,wildlife', '/static/images/MAGSANGYAW LAND OF PRAISE.jpg'),
(9, 'SHELLROCK GARDEN RESORT', 'A tranquil garden resort featuring unique shell-inspired architecture, swimming pools, and tropical landscapes ideal for weddings and family getaways.', 6.386539, 124.953754, 'hotel,resort', '/static/images/SHELLROCK GARDEN RESORT.jpg'),
(10, 'RIVER RANCH RESORT', 'A riverside leisure complex offering water slides, fishing spots, and native-style accommodations along the banks of a refreshing mountain river.', 6.386792, 124.909787, 'hotel,resort', '/static/images/RIVER RANCH RESORT.jpg');

-- --------------------------------------------------------

--
-- Table structure for table `reviews`
--

CREATE TABLE `reviews` (
  `id` int(11) NOT NULL,
  `dest_id` int(11) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `comment` text DEFAULT NULL,
  `rating` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `destinations`
--
ALTER TABLE `destinations`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `reviews`
--
ALTER TABLE `reviews`
  ADD PRIMARY KEY (`id`),
  ADD KEY `dest_id` (`dest_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `reviews`
--
ALTER TABLE `reviews`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `reviews`
--
ALTER TABLE `reviews`
  ADD CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`dest_id`) REFERENCES `destinations` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
