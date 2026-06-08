// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
import {ForgeVault} from "../src/ForgeVault.sol";
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract MockAsset is ERC20 {
    constructor() ERC20("Mock Asset", "MA") {
        _mint(msg.sender, 1_000_000e18);
    }
}

contract ForgeVaultTest is Test {
    ForgeVault vault;
    MockAsset asset;
    address admin = makeAddr("admin");
    address user = makeAddr("user");

    function setUp() public {
        asset = new MockAsset();
        vault = new ForgeVault();
        vault.initialize(address(asset), admin);
        asset.transfer(user, 1000e18);
    }

    function test_deposit_mints_shares() public {
        vm.startPrank(user);
        asset.approve(address(vault), 100e18);
        uint256 shares = vault.deposit(100e18, user);
        vm.stopPrank();
        assertGt(shares, 0);
        assertEq(vault.balanceOf(user), shares);
    }

    function testFuzz_deposit(uint96 amount) public {
        amount = uint96(bound(amount, 1, 1000e18));
        vm.startPrank(user);
        asset.approve(address(vault), amount);
        uint256 shares = vault.deposit(amount, user);
        vm.stopPrank();
        assertEq(vault.convertToAssets(shares), amount);
    }
}
