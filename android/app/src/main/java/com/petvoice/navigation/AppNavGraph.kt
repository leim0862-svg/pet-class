package com.petvoice.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.Pets
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.petvoice.ui.history.HistoryDetailScreen
import com.petvoice.ui.history.HistoryListScreen
import com.petvoice.ui.instant.InstantTranslateScreen
import com.petvoice.ui.pet.PetEditScreen
import com.petvoice.ui.pet.PetListScreen
import com.petvoice.ui.settings.SettingsScreen

sealed class BottomNavItem(
    val route: String,
    val label: String,
    val icon: ImageVector
) {
    data object Instant : BottomNavItem("instant", "即时翻译", Icons.Default.Mic)
    data object Pets : BottomNavItem("pets", "宠物档案", Icons.Default.Pets)
    data object History : BottomNavItem("history", "历史记录", Icons.Default.History)
    data object Settings : BottomNavItem("settings", "设置", Icons.Default.Settings)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AppNavGraph() {
    val navController = rememberNavController()
    val bottomItems = listOf(
        BottomNavItem.Instant,
        BottomNavItem.Pets,
        BottomNavItem.History,
        BottomNavItem.Settings
    )

    Scaffold(
        bottomBar = {
            val navBackStackEntry by navController.currentBackStackEntryAsState()
            val currentDestination = navBackStackEntry?.destination

            // Only show bottom bar on main screens
            val showBottomBar = bottomItems.any { it.route == currentDestination?.route }
            if (showBottomBar) {
                NavigationBar {
                    bottomItems.forEach { item ->
                        NavigationBarItem(
                            icon = { Icon(item.icon, contentDescription = item.label) },
                            label = { Text(item.label) },
                            selected = currentDestination?.hierarchy?.any {
                                it.route == item.route
                            } == true,
                            onClick = {
                                navController.navigate(item.route) {
                                    popUpTo(navController.graph.findStartDestination().id) {
                                        saveState = true
                                    }
                                    launchSingleTop = true
                                    restoreState = true
                                }
                            }
                        )
                    }
                }
            }
        }
    ) { innerPadding ->
        NavHost(
            navController = navController,
            startDestination = BottomNavItem.Instant.route,
            modifier = Modifier.padding(innerPadding)
        ) {
            // Instant translate
            composable(BottomNavItem.Instant.route) {
                InstantTranslateScreen(
                    onNavigateToPets = {
                        navController.navigate(BottomNavItem.Pets.route)
                    }
                )
            }

            // Pet list
            composable(BottomNavItem.Pets.route) {
                PetListScreen(
                    onNavigateToEditPet = { petId ->
                        if (petId != null) {
                            navController.navigate("pets/$petId/edit")
                        } else {
                            navController.navigate("pets/new")
                        }
                    }
                )
            }

            // Pet new
            composable("pets/new") {
                PetEditScreen(
                    petId = null,
                    onNavigateBack = { navController.popBackStack() }
                )
            }

            // Pet edit
            composable(
                route = "pets/{petId}/edit",
                arguments = listOf(navArgument("petId") { type = NavType.LongType })
            ) { backStackEntry ->
                val petId = backStackEntry.arguments?.getLong("petId")
                PetEditScreen(
                    petId = petId,
                    onNavigateBack = { navController.popBackStack() }
                )
            }

            // History list
            composable(BottomNavItem.History.route) {
                HistoryListScreen(
                    onNavigateToDetail = { historyId ->
                        navController.navigate("history/$historyId")
                    }
                )
            }

            // History detail
            composable(
                route = "history/{historyId}",
                arguments = listOf(navArgument("historyId") { type = NavType.LongType })
            ) { backStackEntry ->
                val historyId = backStackEntry.arguments?.getLong("historyId") ?: return@composable
                HistoryDetailScreen(
                    historyId = historyId,
                    onNavigateBack = { navController.popBackStack() }
                )
            }

            // Settings
            composable(BottomNavItem.Settings.route) {
                SettingsScreen()
            }
        }
    }
}
